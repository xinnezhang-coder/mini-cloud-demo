'use strict';

const cloud = require('wx-server-sdk');
const crypto = require('crypto');

cloud.init({
  env: cloud.DYNAMIC_CURRENT_ENV
});

const db = cloud.database();
const users = db.collection('users');
const posts = db.collection('posts');

const DEFAULT_NICKNAME = '微信用户';
const MAX_NICKNAME_LENGTH = 20;
const MAX_AVATAR_LENGTH = 1024;

function success(data) {
  return Object.assign({ success: true }, data || {});
}

function fail(code, message) {
  return { success: false, code: code, message: message };
}

function getOpenid() {
  const context = cloud.getWXContext();
  return context.OPENID || '';
}

function stableUserId(openid) {
  // 32 位十六进制，兼容云数据库对自定义 _id 长度的常见限制。
  return crypto.createHash('md5').update(openid).digest('hex');
}

function normalizeText(value) {
  return String(value === undefined || value === null ? '' : value)
    .replace(/[\u0000-\u001f\u007f]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function isValidAvatar(avatarUrl, openid) {
  if (!avatarUrl) return true;
  if (typeof avatarUrl !== 'string') return false;
  if (avatarUrl.length > MAX_AVATAR_LENGTH) return false;

  // 外部 HTTPS 头像不参与云文件删除，允许保留兼容。
  if (avatarUrl.indexOf('https://') === 0) return true;
  if (avatarUrl.indexOf('cloud://') !== 0) return false;

  const pathStart = avatarUrl.indexOf('/', 8);
  if (pathStart < 0) return false;

  const segments = avatarUrl.slice(pathStart + 1).split('/');
  if (segments.length < 3) return false;
  if (segments[0] !== 'avatars' || segments[1] !== openid) return false;

  for (let i = 0; i < segments.length; i++) {
    if (!segments[i] || segments[i] === '.' || segments[i] === '..') {
      return false;
    }
  }
  return true;
}

function publicUser(user) {
  if (!user) return null;
  return {
    _id: user._id,
    openid: user.openid || '',
    nickname: user.nickname || DEFAULT_NICKNAME,
    avatarUrl: user.avatarUrl || '',
    createTime: user.createTime || null,
    updateTime: user.updateTime || null
  };
}

async function findByOpenid(openid) {
  try {
    const byId = await users.doc(stableUserId(openid)).get();
    if (byId && byId.data) return byId.data;
  } catch (error) {
    // 文档不存在时会抛错，继续尝试按 openid 查询。
  }

  try {
    const byOpenid = await users.where({ openid: openid }).limit(1).get();
    return byOpenid.data && byOpenid.data.length ? byOpenid.data[0] : null;
  } catch (error) {
    return null;
  }
}

/**
 * 云函数写入的文档不会自动带上调用者 _openid，因此业务侧始终保存 openid。
 * 同时尽力写入 _openid，若当前环境将其视为保留字段而拒绝，则自动降级。
 */
async function addUserDocument(user) {
  const withOpenid = Object.assign({}, user);
  try {
    await users.add({ data: withOpenid });
    return;
  } catch (firstError) {
    console.warn(
      '[getUserInfo] add with _openid failed, retrying without it:',
      firstError
    );
    const withoutOpenid = Object.assign({}, user);
    delete withoutOpenid._openid;
    try {
      await users.add({ data: withoutOpenid });
    } catch (secondError) {
      const existing = await findByOpenid(user.openid);
      if (existing) return;
      throw secondError;
    }
  }
}

async function createUser(openid) {
  const now = db.serverDate();
  const user = {
    _id: stableUserId(openid),
    openid: openid,
    _openid: openid,
    nickname: DEFAULT_NICKNAME,
    avatarUrl: '',
    createTime: now,
    updateTime: now
  };

  await addUserDocument(user);
  const saved = await findByOpenid(openid);
  if (!saved) {
    throw new Error('用户初始化失败');
  }
  return saved;
}

async function getOrCreateUser(openid) {
  const existing = await findByOpenid(openid);
  if (existing) return existing;
  return createUser(openid);
}

async function updateUserProfile(openid, event) {
  const current = await getOrCreateUser(openid);

  const nickname = normalizeText(event.nickname);
  if (!nickname) {
    return fail('INVALID_NICKNAME', '昵称不能为空。');
  }
  if (Array.from(nickname).length > MAX_NICKNAME_LENGTH) {
    return fail('INVALID_NICKNAME', '昵称不能超过 20 个字符。');
  }

  let avatarUrl = current.avatarUrl || '';
  if (Object.prototype.hasOwnProperty.call(event, 'avatarUrl')) {
    const nextAvatar = String(event.avatarUrl || '').trim();
    // 未变更的旧头像允许保留；只有新引用才校验目录归属。
    if (nextAvatar !== String(current.avatarUrl || '') && !isValidAvatar(nextAvatar, openid)) {
      return fail('INVALID_AVATAR', '头像地址格式不正确。');
    }
    avatarUrl = nextAvatar;
  }

  const updateData = {
    nickname: nickname,
    avatarUrl: avatarUrl,
    updateTime: db.serverDate()
  };

  await users.doc(current._id).update({ data: updateData });

  // 历史文章使用作者昵称快照，改名后同步更新，避免列表显示旧昵称。
  try {
    await posts.where({ authorId: openid }).update({
      data: { authorName: nickname }
    });
  } catch (error) {
    console.warn('[getUserInfo] sync authorName failed:', error);
  }

  const updated = await findByOpenid(openid);
  return success({
    openid: openid,
    user: publicUser(updated || Object.assign({}, current, updateData)),
    isNew: false
  });
}

exports.main = async (event) => {
  const payload = event || {};
  const openid = getOpenid();

  if (!openid) {
    return fail('AUTH_REQUIRED', '未获取到微信身份，请在小程序内重试。');
  }

  try {
    const action = payload.action || 'get';

    if (action === 'update') {
      return await updateUserProfile(openid, payload);
    }

    if (action !== 'get') {
      return fail('INVALID_ACTION', '不支持的用户操作。');
    }

    const existing = await findByOpenid(openid);
    const user = existing || (await createUser(openid));

    return success({
      openid: openid,
      user: publicUser(user),
      isNew: !existing
    });
  } catch (error) {
    console.error('[getUserInfo] failed:', error);
    const message = String((error && error.message) || '');
    if (message.indexOf('collection') > -1) {
      return fail('DB_NOT_READY', '数据库集合未初始化，请先创建 users 集合。');
    }
    return fail('SERVER_ERROR', '获取用户信息失败，请稍后重试。');
  }
};