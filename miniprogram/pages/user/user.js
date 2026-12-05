const app = getApp();
const config = require('../../config/index');
const { DEFAULT_CATEGORY } = require('../../utils/constants');
const { getInitial } = require('../../utils/format');
const { callFunction, uploadImage, deleteFiles, showError } = require('../../utils/cloud');

Page({
  data: {
    user: null,
    openid: '',
    avatarInitial: '云',
    nicknameLimit: config.limits.nickname,
    categoryUrl:
      '/pages/category/category?category=' +
      encodeURIComponent(DEFAULT_CATEGORY),
    stats: {
      posts: 0,
      likes: 0
    },
    loading: true,
    error: '',
    editing: false,
    saving: false,
    draftNickname: '',
    draftAvatar: '',
    avatarTemp: ''
  },

  onShow() {
    this.loadProfile();
  },

  onPullDownRefresh() {
    this.loadProfile().then(function () {
      wx.stopPullDownRefresh();
    });
  },

  async loadProfile() {
    if (this._loadingProfile) return this._loadingProfile;
    // 编辑资料期间不自动刷新，避免打开系统头像选择器后丢失未保存内容。
    if (this.data.editing || this.data.saving) return Promise.resolve();

    // 已有资料时静默刷新，避免每次从子页面返回都整页闪烁。
    this.setData({
      loading: !this.data.user,
      error: this.data.user ? '' : this.data.error
    });
    const page = this;

    this._loadingProfile = (async function () {
      try {
        const account = await app.ensureUser();
        const db = wx.cloud.database();

        const postsCountPromise = db
          .collection('posts')
          .where({ authorId: account.openid })
          .count()
          .then(function (result) {
            return result.total || 0;
          })
          .catch(function (error) {
            console.warn('[user] count posts failed:', error);
            return 0;
          });

        const likesCountPromise = db
          .collection('likes')
          .where({ openid: account.openid })
          .count()
          .then(function (result) {
            return result.total || 0;
          })
          .catch(function (error) {
            console.warn('[user] count likes failed:', error);
            return 0;
          });

        const counts = await Promise.all([postsCountPromise, likesCountPromise]);
        const user = account.user || {};

        page.setData({
          user: user,
          openid: account.openid,
          avatarInitial: getInitial(user.nickname),
          stats: {
            posts: counts[0],
            likes: counts[1]
          },
          loading: false,
          editing: false,
          draftNickname: user.nickname || '',
          draftAvatar: user.avatarUrl || '',
          avatarTemp: ''
        });
      } catch (error) {
        console.error('[user] load failed:', error);
        if (page.data.user) {
          page.setData({ loading: false });
        } else {
          page.setData({
            loading: false,
            error: '个人资料加载失败，请检查云环境和云函数是否已部署。'
          });
        }
        showError(error, '个人资料加载失败');
      } finally {
        page._loadingProfile = null;
      }
    })();

    return this._loadingProfile;
  },

  openEditor() {
    if (!this.data.user) return;
    this.setData({
      editing: true,
      draftNickname: this.data.user.nickname || '',
      draftAvatar: this.data.user.avatarUrl || '',
      avatarTemp: ''
    });
  },

  closeEditor() {
    if (this.data.saving) return;
    this.setData({
      editing: false,
      avatarTemp: ''
    });
  },

  onNicknameInput(event) {
    this.setData({
      draftNickname: event.detail.value
    });
  },

  onChooseAvatar(event) {
    const avatarUrl = event.detail && event.detail.avatarUrl;
    if (!avatarUrl) return;
    this.setData({
      avatarTemp: avatarUrl,
      draftAvatar: avatarUrl
    });
  },

  async saveProfile() {
    if (this.data.saving || !this.data.user) return;

    const nickname = String(this.data.draftNickname || '')
      .replace(/[\u0000-\u001f\u007f]/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();

    if (!nickname) {
      wx.showToast({ title: '昵称不能为空', icon: 'none' });
      return;
    }
    if (Array.from(nickname).length > config.limits.nickname) {
      wx.showToast({ title: '昵称不能超过 20 个字符', icon: 'none' });
      return;
    }

    this.setData({ saving: true });
    wx.showLoading({ title: '保存中', mask: true });

    let avatarUrl = this.data.user.avatarUrl || '';
    let uploadedAvatar = '';
    const oldAvatar = avatarUrl;

    try {
      if (this.data.avatarTemp) {
        avatarUrl = await uploadImage(
          this.data.avatarTemp,
          'avatars',
          this.data.openid
        );
        uploadedAvatar = avatarUrl;
      }

      const result = await callFunction('getUserInfo', {
        action: 'update',
        nickname: nickname,
        avatarUrl: avatarUrl
      });

      const updatedUser = result.user || Object.assign({}, this.data.user, {
        nickname: nickname,
        avatarUrl: avatarUrl
      });

      app.setUser(result.openid || this.data.openid, updatedUser);
      app.markHomeRefresh();

      if (
        uploadedAvatar &&
        oldAvatar &&
        oldAvatar !== uploadedAvatar &&
        oldAvatar.indexOf('/avatars/' + this.data.openid + '/') > -1
      ) {
        deleteFiles([oldAvatar]);
      }

      this.setData({
        user: updatedUser,
        avatarInitial: getInitial(updatedUser.nickname),
        editing: false,
        saving: false,
        avatarTemp: '',
        draftNickname: updatedUser.nickname || nickname,
        draftAvatar: updatedUser.avatarUrl || avatarUrl
      });

      wx.hideLoading();
      wx.showToast({ title: '资料已更新', icon: 'success' });
    } catch (error) {
      if (uploadedAvatar && error && error.isBusiness) {
        deleteFiles([uploadedAvatar]);
      }
      wx.hideLoading();
      this.setData({ saving: false });
      showError(error, '保存资料失败');
    }
  },

  goPublish() {
    wx.switchTab({
      url: '/pages/publish/publish'
    });
  },

  onMenuTap(event) {
    const url = event.currentTarget.dataset.url;
    if (!url) return;
    wx.navigateTo({ url: url });
  },

  onShareAppMessage() {
    return {
      title: '云笺 · 把日子写成文章',
      path: '/pages/index/index',
      imageUrl: '/images/share-cover.png'
    };
  }
});