'use strict';

const cloud = require('wx-server-sdk');
const crypto = require('crypto');

cloud.init({
  env: cloud.DYNAMIC_CURRENT_ENV
});

const db = cloud.database();
const posts = db.collection('posts');
const likes = db.collection('likes');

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

/**
 * 同一个用户对同一篇文章使用固定 _id，数据库层天然阻止重复点赞。
 */
function stableLikeId(postId, openid) {
  // 32 位十六进制，兼容云数据库对自定义 _id 长度的常见限制。
  return crypto.createHash('md5').update(postId + '|' + openid).digest('hex');
}

async function findLike(postId, openid, likeId) {
  try {
    const byId = await likes.doc(likeId).get();
    if (byId && byId.data) return byId.data;
  } catch (error) {
    // 尚未点赞时会进入这里。
  }

  try {
    const byQuery = await likes
      .where({ postId: postId, openid: openid })
      .limit(1)
      .get();
    return byQuery.data && byQuery.data.length ? byQuery.data[0] : null;
  } catch (error) {
    return null;
  }
}

/**
 * 云函数新增记录不会自动填充 _openid，业务查询使用自定义 openid 字段。
 * 同时尽量保留 _openid 字段；若环境拒绝该字段，则自动降级后重试。
 */
async function addLikeDocument(data, postId, openid, likeId) {
  try {
    await likes.add({ data: data });
    return;
  } catch (firstError) {
    console.warn(
      '[toggleLike] add with _openid failed, retrying without it:',
      firstError
    );
    const fallback = Object.assign({}, data);
    delete fallback._openid;
    try {
      await likes.add({ data: fallback });
    } catch (secondError) {
      const existing = await findLike(postId, openid, likeId);
      if (existing) return;
      throw secondError;
    }
  }
}

async function syncLikeCount(postId) {
  const countResult = await likes.where({ postId: postId }).count();
  const count = Math.max(0, Number(countResult.total) || 0);

  const updateResult = await posts.doc(postId).update({
    data: { likes: count }
  });

  // update 的 updated 在某些情况下表示“实际发生变化”的记录数；
  // 当多个请求重算出相同 count 时可能为 0，不能据此判断文章不存在。
  if (!updateResult.stats) {
    throw new Error('文章点赞数更新失败');
  }

  return count;
}

exports.main = async (event) => {
  const payload = event || {};
  const openid = getOpenid();

  if (!openid) {
    return fail('AUTH_REQUIRED', '未获取到微信身份，请在小程序内重试。');
  }

  const postId = String(payload.postId || '').trim();
  if (!postId) {
    return fail('INVALID_POST', '缺少文章 ID。');
  }

  try {
    await posts.doc(postId).get();
  } catch (error) {
    return fail('NOT_FOUND', '文章不存在或已被删除。');
  }

  const likeId = stableLikeId(postId, openid);

  try {
    const existing = await findLike(postId, openid, likeId);
    let liked = false;

    if (existing) {
      await likes.doc(existing._id).remove();
      liked = false;
    } else {
      await addLikeDocument(
        {
          _id: likeId,
          postId: postId,
          openid: openid,
          _openid: openid,
          createTime: db.serverDate()
        },
        postId,
        openid,
        likeId
      );
      liked = true;
    }

    let likesCount = null;
    try {
      likesCount = await syncLikeCount(postId);
    } catch (error) {
      // 点赞关系已经写入/删除，计数回写失败不应让整个操作回滚为失败，
      // 否则客户端会显示与真实点赞状态相反的爱心。
      console.warn('[toggleLike] sync count failed:', error);
    }

    return success({
      liked: liked,
      likes: likesCount === null ? undefined : likesCount
    });
  } catch (error) {
    console.error('[toggleLike] failed:', error);
    const message = String((error && error.message) || '');
    if (message.indexOf('collection') > -1) {
      return fail('DB_NOT_READY', '数据库集合未初始化，请先创建 likes 集合。');
    }
    return fail('SERVER_ERROR', '点赞操作失败，请稍后重试。');
  }
};