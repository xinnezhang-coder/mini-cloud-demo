'use strict';

const cloud = require('wx-server-sdk');

cloud.init({
  env: cloud.DYNAMIC_CURRENT_ENV
});

const db = cloud.database();
const _ = db.command;
const MAX_FILES = 20;
const MAX_FILE_ID_LENGTH = 1024;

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
 * 只接受云存储中 covers/ 目录下的 fileID。
 * 同时拒绝路径穿越字符，避免被当成任意文件签名接口。
 */
function normalizeFileID(value) {
  if (typeof value !== 'string') return '';
  const fileID = value.trim();
  if (!fileID || fileID.length > MAX_FILE_ID_LENGTH) return '';
  if (fileID.indexOf('cloud://') !== 0) return '';
  if (fileID.indexOf('/covers/') === -1) return '';
  if (fileID.indexOf('..') > -1) return '';
  return fileID;
}

exports.main = async (event) => {
  const openid = getOpenid();
  if (!openid) {
    return fail('AUTH_REQUIRED', '未获取到微信身份，请在小程序内重试。');
  }

  const payload = event || {};
  const rawList = Array.isArray(payload.fileIDs) ? payload.fileIDs : [];
  const fileIDs = [];

  for (let i = 0; i < rawList.length && fileIDs.length < MAX_FILES; i++) {
    const fileID = normalizeFileID(rawList[i]);
    if (fileID && fileIDs.indexOf(fileID) === -1) {
      fileIDs.push(fileID);
    }
  }

  if (!fileIDs.length) {
    return success({ urls: [] });
  }

  try {
    // 只给 posts 集合中真实使用中的封面签名，不暴露头像或其他私有文件。
    const postResult = await db
      .collection('posts')
      .where({ cover: _.in(fileIDs) })
      .field({ cover: true })
      .limit(MAX_FILES)
      .get();

    const allowed = [];
    (postResult.data || []).forEach(function (post) {
      const cover = post.cover;
      if (cover && allowed.indexOf(cover) === -1) {
        allowed.push(cover);
      }
    });

    if (!allowed.length) {
      return success({ urls: [] });
    }

    // 私有读文件的临时链接默认只有 10 分钟，显式设置 1 小时；
    // 前端仍只缓存 8 分钟，避免平台忽略 maxAge 时拿到过期地址。
    const result = await cloud.getTempFileURL({
      fileList: allowed.map(function (fileID) {
        return { fileID: fileID, maxAge: 3600 };
      })
    });
    const urls = (result.fileList || [])
      .filter(function (item) {
        return item && item.status === 0 && item.tempFileURL;
      })
      .map(function (item) {
        return {
          fileID: item.fileID,
          tempFileURL: item.tempFileURL
        };
      });

    return success({ urls: urls });
  } catch (error) {
    console.error('[getCoverUrls] failed:', error);
    const message = String((error && error.message) || '');
    if (message.indexOf('collection') > -1) {
      return fail('DB_NOT_READY', '文章集合未初始化，暂时无法读取封面。');
    }
    return fail('SERVER_ERROR', '封面地址生成失败，请稍后重试。');
  }
};