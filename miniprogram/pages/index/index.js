const app = getApp();
const config = require('../../config/index');
const { CATEGORIES, DEFAULT_CATEGORY } = require('../../utils/constants');
const { fetchPosts } = require('../../utils/post-query');
const { showError } = require('../../utils/cloud');

Page({
  data: {
    categories: CATEGORIES,
    activeCategory: '',
    posts: [],
    total: 0,
    page: 0,
    pageSize: config.pageSize,
    loading: true,
    loadingMore: false,
    hasMore: true,
    error: '',
    skeletonList: [1, 2, 3]
  },

  onLoad() {
    this.loadFirstPage();
  },

  onShow() {
    if (app.globalData.homeNeedsRefresh) {
      app.globalData.homeNeedsRefresh = false;
      this.loadFirstPage();
    }
  },

  onPullDownRefresh() {
    this.loadFirstPage().then(function () {
      wx.stopPullDownRefresh();
    });
  },

  onReachBottom() {
    this.loadMore();
  },

  async loadFirstPage() {
    const requestId = (this._requestId || 0) + 1;
    this._requestId = requestId;

    this.setData({
      loading: true,
      loadingMore: false,
      error: '',
      page: 0,
      hasMore: true
    });

    try {
      const result = await fetchPosts({
        category: this.data.activeCategory,
        page: 0,
        pageSize: this.data.pageSize
      });

      if (requestId !== this._requestId) return;

      this.setData({
        posts: result.list,
        total: result.total,
        page: 0,
        hasMore: result.hasMore,
        loading: false
      });
    } catch (error) {
      if (requestId !== this._requestId) return;
      console.error('[index] load failed:', error);
      this.setData({
        loading: false,
        error: '文章加载失败，请检查云环境、集合和云函数是否已配置。'
      });
      showError(error, '文章加载失败');
    }
  },

  async loadMore() {
    if (this.data.loading || this.data.loadingMore || !this.data.hasMore) return;

    const requestId = this._requestId;
    const nextPage = this.data.page + 1;
    this.setData({ loadingMore: true });

    try {
      const result = await fetchPosts({
        category: this.data.activeCategory,
        page: nextPage,
        pageSize: this.data.pageSize
      });

      if (requestId !== this._requestId) {
        this.setData({ loadingMore: false });
        return;
      }

      this.setData({
        posts: this.data.posts.concat(result.list),
        total: result.total,
        page: nextPage,
        hasMore: result.hasMore,
        loadingMore: false
      });
    } catch (error) {
      if (requestId !== this._requestId) {
        this.setData({ loadingMore: false });
        return;
      }
      this.setData({ loadingMore: false });
      showError(error, '加载更多失败');
    }
  },

  onCategoryTap(event) {
    const category = event.currentTarget.dataset.category || '';
    if (category === this.data.activeCategory) return;

    this.setData({
      activeCategory: category,
      posts: [],
      total: 0
    });
    this.loadFirstPage();
    wx.pageScrollTo({ scrollTop: 0, duration: 200 });
  },

  onRetry() {
    this.loadFirstPage();
  },

  goPublish() {
    wx.switchTab({
      url: '/pages/publish/publish'
    });
  },

  goCategory() {
    wx.navigateTo({
      url:
        '/pages/category/category?category=' +
        encodeURIComponent(this.data.activeCategory || DEFAULT_CATEGORY)
    });
  },

  goAiAssistant() {
    wx.navigateTo({
      url: '/pages/ai-assistant/ai-assistant'
    });
  },

  onShareAppMessage() {
    return {
      title: '云笺 · 把日子写成文章',
      path: '/pages/index/index',
      imageUrl: '/images/share-cover.png'
    };
  },

  onShareTimeline() {
    return {
      title: '云笺 · 把日子写成文章',
      imageUrl: '/images/share-cover.png'
    };
  }
});