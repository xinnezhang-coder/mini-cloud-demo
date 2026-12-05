const config = require('./config/index');
const { callFunction } = require('./utils/cloud');

App({
  globalData: {
    appName: config.appName,
    cloudReady: false,
    cloudInitError: '',
    openid: '',
    userInfo: null,
    homeNeedsRefresh: false
  },

  onLaunch() {
    if (!wx.cloud) {
      this.globalData.cloudInitError = '当前基础库版本过低，请升级微信开发者工具后重试。';
      console.error('[app] wx.cloud is not available');
      return;
    }

    try {
      // 显式指定 cloud1 环境，避免开发者工具切换默认环境后连到其他资源。
      wx.cloud.init({
        env: config.cloudEnvId,
        traceUser: true
      });
      this.globalData.cloudReady = true;

      // 提前初始化用户资料，失败不阻塞首页展示；用户点击相关功能时会再次尝试。
      this.ensureUser().catch(function (error) {
        console.warn('[app] initialize user failed:', error);
      });
    } catch (error) {
      this.globalData.cloudInitError = '云开发初始化失败，请检查云环境配置。';
      console.error('[app] cloud init failed:', error);
    }
  },

  /**
   * 获取或初始化当前用户。同一时刻只发起一个请求。
   */
  ensureUser(force) {
    const app = this;
    if (!this.globalData.cloudReady) {
      return Promise.reject(
        new Error(this.globalData.cloudInitError || '云开发尚未初始化，请检查环境和基础库版本。')
      );
    }

    if (!force && this.globalData.openid && this.globalData.userInfo) {
      return Promise.resolve({
        openid: this.globalData.openid,
        user: this.globalData.userInfo
      });
    }

    if (this._userPromise) {
      return this._userPromise;
    }

    const request = callFunction('getUserInfo', { action: 'get' }).then(function (result) {
      const user = result.user || {};
      app.globalData.openid = result.openid || user.openid || '';
      app.globalData.userInfo = user;
      return {
        openid: app.globalData.openid,
        user: user
      };
    });

    this._userPromise = request.then(
      function (result) {
        app._userPromise = null;
        return result;
      },
      function (error) {
        app._userPromise = null;
        throw error;
      }
    );

    return this._userPromise;
  },

  setUser(openid, user) {
    this.globalData.openid = openid || this.globalData.openid;
    this.globalData.userInfo = user || this.globalData.userInfo;
  },

  markHomeRefresh() {
    this.globalData.homeNeedsRefresh = true;
  },

  onError(error) {
    console.error('[app] uncaught error:', error);
  }
});