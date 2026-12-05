'use strict';

const cloud = require('wx-server-sdk');

cloud.init({
  env: cloud.DYNAMIC_CURRENT_ENV
});

const db = cloud.database();
const posts = db.collection('posts');
const _ = db.command;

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
    const updateResult = await posts.doc(postId).update({
      data: {
        views: _.inc(1)
      }
    });

    if (!updateResult.stats || updateResult.stats.updated === 0) {
      return fail('NOT_FOUND', '文章不存在或已被删除。');
    }

    const result = await posts.doc(postId).field({ views: true }).get();
    return success({
      views: Number(result.data && result.data.views) || 0
    });
  } catch (error) {
    console.error('[updateView] failed:', error);
    const message = String((error && error.message) || '');
    if (message.indexOf('collection') > -1) {
      return fail('DB_NOT_READY', '数据库集合未初始化，请先创建 posts 集合。');
    }
    return fail('SERVER_ERROR', '浏览量更新失败。');
  }
};