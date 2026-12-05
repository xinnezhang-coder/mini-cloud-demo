'use strict';

const cloud = require('wx-server-sdk');

cloud.init({
  env: cloud.DYNAMIC_CURRENT_ENV
});

const db = cloud.database();
const posts = db.collection('posts');
const users = db.collection('users');

const CATEGORY_NAMES = ['技术学习', '生活随笔', '学习笔记', '其他'];
const MAX_TITLE_LENGTH = 60;
const MAX_CONTENT_LENGTH = 20000;
const MAX_SUMMARY_LENGTH = 120;
const MAX_COVER_LENGTH = 1024;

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

function normalizeTitle(value) {
  return String(value === undefined || value === null ? '' : value)
    .replace(/[\u0000-\u001f\u007f]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function normalizeSummary(value) {
  return String(value === undefined || value === null ? '' : value)
    .replace(/[\u0000-\u001f\u007f]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function normalizeContent(value) {
  return String(value === undefined || value === null ? '' : value)
    .replace(/\u0000/g, '')
    .replace(/\r\n/g, '\n')
    .trim();
}

function isOwnedCloudFile(value, openid, folder) {
  if (typeof value !== 'string') return false;
  if (!value || value.length > MAX_COVER_LENGTH) return false;
  if (value.indexOf('cloud://') !== 0) return false;

  const pathStart = value.indexOf('/', 8);
  if (pathStart < 0) return false;

  const segments = value.slice(pathStart + 1).split('/');
  if (segments.length < 3) return false;
  if (segments[0] !== folder || segments[1] !== openid) return false;

  for (let i = 0; i < segments.length; i++) {
    if (!segments[i] || segments[i] === '.' || segments[i] === '..') {
      return false;
    }
  }
  return true;
}

async function getAuthorName(openid, fallback) {
  try {
    const result = await users.where({ openid: openid }).limit(1).get();
    if (result.data && result.data.length && result.data[0].nickname) {
      return String(result.data[0].nickname).trim() || fallback;
    }
  } catch (error) {
    console.warn('[updatePost] read author failed:', error);
  }
  return fallback || '微信用户';
}

async function removeOldCover(fileID, openid) {
  if (!isOwnedCloudFile(fileID, openid, 'covers')) return;
  try {
    await cloud.deleteFile({ fileList: [fileID] });
  } catch (error) {
    console.warn('[updatePost] delete old cover failed:', error);
  }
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

  let current;
  try {
    const result = await posts.doc(postId).get();
    current = result.data;
  } catch (error) {
    return fail('NOT_FOUND', '文章不存在或已被删除。');
  }

  if (!current || !current.authorId) {
    return fail('NOT_FOUND', '文章不存在或已被删除。');
  }
  if (current.authorId !== openid) {
    return fail('FORBIDDEN', '只能修改自己发布的文章。');
  }

  const title = normalizeTitle(payload.title);
  const content = normalizeContent(payload.content);
  const category = String(payload.category || '').trim();
  const currentCover = current.cover || '';
  let cover =
    payload.cover === undefined ? currentCover : String(payload.cover || '').trim();
  let summary = normalizeSummary(payload.summary);

  if (!title) {
    return fail('INVALID_TITLE', '请填写文章标题。');
  }
  if (Array.from(title).length > MAX_TITLE_LENGTH) {
    return fail('INVALID_TITLE', '文章标题不能超过 60 个字符。');
  }
  if (!content) {
    return fail('INVALID_CONTENT', '请填写文章正文。');
  }
  if (Array.from(content).length > MAX_CONTENT_LENGTH) {
    return fail('INVALID_CONTENT', '文章正文不能超过 20000 个字符。');
  }
  if (CATEGORY_NAMES.indexOf(category) === -1) {
    return fail('INVALID_CATEGORY', '请选择有效的文章分类。');
  }
  // 未变更的旧封面（历史路径）允许保留；只有新引用才校验目录归属。
  const unchangedCover = cover === currentCover;
  if (cover && !unchangedCover && !isOwnedCloudFile(cover, openid, 'covers')) {
    return fail('INVALID_COVER', '封面图片地址不正确，请重新上传。');
  }
  if (!cover) {
    cover = '';
  }

  if (!summary) {
    summary = Array.from(content.replace(/\s+/g, ' '))
      .slice(0, 100)
      .join('')
      .trim();
  }
  if (Array.from(summary).length > MAX_SUMMARY_LENGTH) {
    summary = Array.from(summary).slice(0, MAX_SUMMARY_LENGTH).join('');
  }

  try {
    const authorName = await getAuthorName(openid, current.authorName);
    const result = await posts.doc(postId).update({
      data: {
        title: title,
        content: content,
        cover: cover,
        category: category,
        summary: summary,
        authorName: authorName,
        updateTime: db.serverDate()
      }
    });

    if (!result.stats || result.stats.updated === 0) {
      return fail('NOT_FOUND', '文章不存在或已被删除。');
    }

    if (current.cover && current.cover !== cover) {
      await removeOldCover(current.cover, openid);
    }

    return success({ postId: postId });
  } catch (error) {
    console.error('[updatePost] failed:', error);
    const message = String((error && error.message) || '');
    if (message.indexOf('collection') > -1) {
      return fail('DB_NOT_READY', '数据库集合未初始化，请先创建 posts 集合。');
    }
    return fail('SERVER_ERROR', '保存失败，请稍后重试。');
  }
};