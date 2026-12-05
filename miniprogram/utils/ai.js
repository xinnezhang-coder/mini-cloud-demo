/**
 * AI 后端请求封装。
 * 微信小程序端只保存服务地址，不保存、不读取任何模型 API Key。
 */
const config = require('../config/index');

function serviceBase() {
  return String(config.aiBaseUrl || '').replace(/\/+$/, '');
}

function errorMessage(response) {
  const data = response && response.data;
  if (data && typeof data === 'object') {
    if (data.message) return String(data.message);
    if (data.detail) {
      if (typeof data.detail === 'string') return data.detail;
      if (Array.isArray(data.detail) && data.detail[0] && data.detail[0].msg) {
        return String(data.detail[0].msg);
      }
    }
  }
  return '';
}

function request(path, data, method) {
  const base = serviceBase();
  if (!base) {
    return Promise.reject(new Error('AI 服务地址未配置，请检查 miniprogram/config/index.js。'));
  }

  return new Promise(function (resolve, reject) {
    wx.request({
      url: base + path,
      method: method || 'POST',
      data: data || {},
      timeout: config.aiTimeoutMs || 60000,
      header: {
        'content-type': 'application/json'
      },
      success(response) {
        if (response.statusCode >= 200 && response.statusCode < 300) {
          resolve(response.data || {});
          return;
        }
        const message =
          errorMessage(response) ||
          'AI 服务返回异常（HTTP ' + response.statusCode + '）。';
        const error = new Error(message);
        error.statusCode = response.statusCode;
        error.code = response.data && response.data.code;
        reject(error);
      },
      fail(error) {
        const raw = String((error && error.errMsg) || '');
        let message = 'AI 服务连接失败，请确认 FastAPI 已启动且地址可访问。';
        if (raw.indexOf('timeout') > -1) {
          message = 'AI 服务响应超时，请稍后重试。';
        }
        const wrapped = new Error(message);
        wrapped.original = error;
        reject(wrapped);
      }
    });
  });
}

function generateTitle(content) {
  return request('/api/ai/generate-title', { content: content });
}

function generateSummary(content) {
  return request('/api/ai/generate-summary', { content: content });
}

function polish(content) {
  return request('/api/ai/polish', { content: content });
}

function agentChat(sessionId, message) {
  return request('/api/agent/chat', {
    session_id: sessionId,
    message: message
  });
}

function clearSession(sessionId) {
  return request('/api/agent/session/' + encodeURIComponent(sessionId), {}, 'DELETE');
}

function health() {
  return request('/health', {}, 'GET');
}

module.exports = {
  request,
  generateTitle,
  generateSummary,
  polish,
  agentChat,
  clearSession,
  health
};