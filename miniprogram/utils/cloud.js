/**
 * 云开发调用封装：统一处理云函数返回、错误提示和图片上传。
 */

function isBusinessError(error) {
  return !!(error && error.isBusiness);
}

function normalizeError(error) {
  const raw = (error && (error.errMsg || error.message)) || '';
  const text = String(raw);

  if (text.indexOf('FunctionName parameter could not be found') > -1 ||
      text.indexOf('Function not found') > -1 ||
      text.indexOf('function not found') > -1) {
    return '云函数尚未部署，请先在开发者工具中上传并部署云函数。';
  }
  if (text.indexOf('env') > -1 && (text.indexOf('invalid') > -1 || text.indexOf('not found') > -1)) {
    return '云开发环境未正确配置，请检查 miniprogram/config/index.js。';
  }
  if (text.indexOf('collection not exists') > -1 || text.indexOf('Collection not exists') > -1) {
    return '数据库集合尚未创建，请先创建 posts、users、likes 集合。';
  }
  if (text.indexOf('permission denied') > -1 || text.indexOf('Permission denied') > -1) {
    return '没有权限执行此操作，请检查数据库安全规则。';
  }
  if (text.indexOf('timeout') > -1 || text.indexOf('network') > -1) {
    return '网络开小差了，请稍后重试。';
  }
  return '';
}

function callFunction(name, data) {
  if (!wx.cloud) {
    return Promise.reject(new Error('当前基础库不支持云开发，请升级微信开发者工具。'));
  }

  return wx.cloud
    .callFunction({
      name,
      data: data || {}
    })
    .then(function (response) {
      const result = response && response.result ? response.result : {};
      if (result.success === false) {
        const error = new Error(result.message || '操作失败，请稍后重试。');
        error.code = result.code || 'BUSINESS_ERROR';
        error.isBusiness = true;
        throw error;
      }
      return result;
    })
    .catch(function (error) {
      if (isBusinessError(error)) throw error;

      console.error('[cloud] ' + name + ' failed:', error);
      const friendly = normalizeError(error);
      const wrapped = new Error(friendly || '操作失败，请稍后重试。');
      wrapped.code = (error && error.code) || 'CLOUD_ERROR';
      wrapped.original = error;
      throw wrapped;
    });
}

function showError(error, fallback) {
  const message = (error && error.message) || fallback || '操作失败，请稍后重试。';
  const shortMessage = message.length > 30 ? message.slice(0, 29) + '…' : message;
  wx.showToast({
    title: shortMessage,
    icon: 'none',
    duration: 2600
  });
}

function getExtension(filePath) {
  const cleanPath = String(filePath || '').split('?')[0];
  const index = cleanPath.lastIndexOf('.');
  if (index === -1) return 'jpg';
  const ext = cleanPath.slice(index + 1).toLowerCase();
  const allowed = ['jpg', 'jpeg', 'png', 'webp', 'gif'];
  return allowed.indexOf(ext) > -1 ? ext : 'jpg';
}

/**
 * 上传本地临时图片到云存储，返回 fileID。
 * folder 只允许 covers / avatars，由调用方传入固定值。
 */
function uploadImage(filePath, folder, ownerKey) {
  if (!filePath) {
    return Promise.reject(new Error('没有可上传的图片。'));
  }
  if (!wx.cloud) {
    return Promise.reject(new Error('当前基础库不支持云开发。'));
  }
  if (!/^[A-Za-z0-9_-]{8,128}$/.test(String(ownerKey || ''))) {
    return Promise.reject(new Error('缺少有效的用户标识，无法上传图片。'));
  }

  const safeFolder = folder === 'avatars' ? 'avatars' : 'covers';
  const ext = getExtension(filePath);
  const random = Math.random().toString(36).slice(2, 10);
  // 路径中加入本人 OPENID，云函数可据此拒绝删除或引用其他用户的文件。
  const cloudPath =
    safeFolder +
    '/' +
    ownerKey +
    '/' +
    Date.now() +
    '-' +
    random +
    '.' +
    ext;

  return wx.cloud
    .uploadFile({
      cloudPath: cloudPath,
      filePath: filePath
    })
    .then(function (result) {
      if (!result || !result.fileID) {
        throw new Error('图片上传失败，请重试。');
      }
      return result.fileID;
    })
    .catch(function (error) {
      console.error('[cloud] upload failed:', error);
      const friendly = normalizeError(error);
      throw new Error(friendly || '图片上传失败，请检查网络和云存储权限。');
    });
}

function deleteFiles(fileIDs) {
  const list = (fileIDs || []).filter(function (fileID) {
    return typeof fileID === 'string' && fileID.indexOf('cloud://') === 0;
  });
  if (!list.length || !wx.cloud) return Promise.resolve();
  return wx.cloud.deleteFile({ fileList: list }).catch(function (error) {
    console.warn('[cloud] delete file failed:', error);
  });
}

module.exports = {
  callFunction,
  showError,
  uploadImage,
  deleteFiles
};