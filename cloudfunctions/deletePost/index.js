'use strict';

const cloud = require('wx-server-sdk');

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
 * 只删除当前作者目录下的封面，避免恶意引用他人 fileID 后借管理端权限误删。
 */
function isOwnedCover(fileID, openid) {
  if (typeof fileID !== 'string' || fileID.length > 1024) return false;
  if (fileID.indexOf('cloud://') !== 0) return false;

  const pathStart = fileID.indexOf('/', 8);
  if (pathStart < 0) return false;

  const segments = fileID.slice(pathStart + 1).split('/');
  if (segments.length < 3) return false;
  if (segments[0] !== 'covers' || segments[1] !== openid) return false;

  for (let i = 0; i < segments.length; i++) {
    if (!segments[i] || segments[i] === '.' || segments[i] === '..') {
      return false;
    }
  }
  return true;
}

async function removeCover(fileID, openid) {
  if (!isOwnedCover(fileID, openid)) return;
  try {
    await cloud.deleteFile({ fileList: [fileID] });
  } catch (error) {
    console.warn('[deletePost] delete cover failed:', error);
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
    return fail('FORBIDDEN', '只能删除自己发布的文章。');
  }

  try {
    const removed = await posts.doc(postId).remove();
    if (!removed.stats || removed.stats.removed === 0) {
      return fail('NOT_FOUND', '文章不存在或已被删除。');
    }
  } catch (error) {
    console.error('[deletePost] remove post failed:', error);
    return fail('SERVER_ERROR', '删除失败，请稍后重试。');
  }

  // 文章删除成功后再清理关联点赞，清理失败不影响文章删除结果。
  try {
    await likes.where({ postId: postId }).remove();
  } catch (error) {
    console.warn('[deletePost] remove likes failed:', error);
  }

  await removeCover(current.cover, openid);

  return success({ postId: postId });
};