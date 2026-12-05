/**
 * 全局配置
 *
 * cloudEnvId 是微信云开发环境 ID，不是 AppID。
 * 当前项目使用的真实云开发环境：cloud1
 * 环境 ID：cloud1-d1gz7r2sjf72be78e
 * 该 ID 会由 app.js 显式传给 wx.cloud.init，客户端数据库、云函数和云存储都使用此环境。
 */
module.exports = {
  appName: '云笺',
  cloudEnvId: 'cloud1-d1gz7r2sjf72be78e',
  // 小程序端单次查询最多返回 20 条，请勿把 pageSize 调到 20 以上。
  pageSize: 10,
  // AI 后端地址：本地开发默认 FastAPI 8000 端口。
  // 真机调试必须改成手机可访问的 HTTPS 域名；不能把 localhost 当作手机地址。
  aiBaseUrl: 'http://127.0.0.1:8000',
  aiTimeoutMs: 60000,
  limits: {
    title: 60,
    content: 20000,
    summary: 120,
    nickname: 20,
    coverSize: 5 * 1024 * 1024
  }
};