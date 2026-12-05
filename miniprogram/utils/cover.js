const { callFunction } = require('./cloud');

// 私有读文件的临时链接默认只有 10 分钟；云函数虽然请求了 1 小时有效期，
// 前端仍保守缓存 8 分钟，避免平台忽略 maxAge 时拿到过期地址。
const CACHE_TTL = 8 * 60 * 1000;
const cache = {};

function isCloudCover(value) {
  return (
    typeof value === 'string' &&
    value.indexOf('cloud://') === 0 &&
    value.indexOf('/covers/') > -1 &&
    value.indexOf('..') === -1
  );
}

function readCache(fileID) {
  const item = cache[fileID];
  if (!item) return '';
  if (item.expireAt <= Date.now()) {
    delete cache[fileID];
    return '';
  }
  return item.url;
}

function writeCache(fileID, url) {
  if (!fileID || !url) return;
  cache[fileID] = {
    url: url,
    expireAt: Date.now() + CACHE_TTL
  };
}

/**
 * 给文章列表中的封面补充 coverUrl。
 *
 * 云存储当前是私有读时，直接把 cloud:// fileID 给 <image> 只能让上传者本人看到。
 * getCoverUrls 云函数以管理端权限生成临时签名地址，因此其他用户也能读取公开文章封面。
 * 如果签名失败，保留原 cover，页面仍会尝试直接加载（上传者本人场景可用）。
 */
function resolveCoverUrls(posts) {
  const list = Array.isArray(posts) ? posts : posts ? [posts] : [];
  if (!list.length) return Promise.resolve(list);

  const missing = [];
  list.forEach(function (post) {
    if (!post || !isCloudCover(post.cover)) return;

    const cached = readCache(post.cover);
    if (cached) {
      post.coverUrl = cached;
      return;
    }
    post.coverUrl = '';
    if (missing.indexOf(post.cover) === -1) {
      missing.push(post.cover);
    }
  });

  if (!missing.length) {
    return Promise.resolve(list);
  }

  return callFunction('getCoverUrls', { fileIDs: missing.slice(0, 20) })
    .then(function (result) {
      const urls = result.urls || [];
      urls.forEach(function (item) {
        writeCache(item.fileID, item.tempFileURL);
      });

      list.forEach(function (post) {
        if (post && post.cover) {
          post.coverUrl = readCache(post.cover) || post.coverUrl || '';
        }
      });
      return list;
    })
    .catch(function (error) {
      console.warn('[cover] resolve temp url failed:', error);
      return list;
    });
}

module.exports = {
  resolveCoverUrls,
  isCloudCover
};