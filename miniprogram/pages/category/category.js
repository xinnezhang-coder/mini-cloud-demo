const config = require('../../config/index');
const {
  CATEGORIES,
  CATEGORY_NAMES,
  getCategory,
  DEFAULT_CATEGORY
} = require('../../utils/constants');
const { fetchPosts } = require('../../utils/post-query');
const { showError } = require('../../utils/cloud');

Page({
  data: {
    categories: CATEGORIES,
    activeCategory: DEFAULT_CATEGORY,
    activeMeta: getCategory(DEFAULT_CATEGORY),
    posts: [],
    total: 0,
    page: 0,
    pageSize: config.pageSize,
    loading: true,
    loadingMore: false,
    hasMore: true,
    error: '',
    skeletonList: [1, 2]
  },

  onLoad(options) {
    let category = DEFAULT_CATEGORY;
    if (options && options.category) {
      try {
        category = decodeURIComponent(options.category);
      } catch (error) {
        category = options.category;
      }
    }

    if (CATEGORY_NAMES.indexOf(category) === -1) {
      category = DEFAULT_CATEGORY;
    }
    const meta = getCategory(category);
    this.setData({
      activeCategory: meta.name,
      activeMeta: meta
    });
    wx.setNavigationBarTitle({ title: '分类 · ' + meta.name });
    this.loadFirstPage();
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
      console.error('[category] load failed:', error);
      this.setData({
        loading: false,
        error: '分类文章加载失败，请检查云环境与数据库配置。'
      });
      showError(error, '加载失败');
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
    const name = event.currentTarget.dataset.category || DEFAULT_CATEGORY;
    if (name === this.data.activeCategory) return;

    const meta = getCategory(name);
    this.setData({
      activeCategory: meta.name,
      activeMeta: meta,
      posts: [],
      total: 0
    });
    wx.setNavigationBarTitle({ title: '分类 · ' + meta.name });
    this.loadFirstPage();
    wx.pageScrollTo({ scrollTop: 0, duration: 200 });
  },

  onRetry() {
    this.loadFirstPage();
  },

  goHome() {
    wx.switchTab({
      url: '/pages/index/index'
    });
  },

  goPublish() {
    wx.switchTab({
      url: '/pages/publish/publish'
    });
  },

  onShareAppMessage() {
    return {
      title: '云笺 · ' + this.data.activeMeta.name,
      path:
        '/pages/category/category?category=' +
        encodeURIComponent(this.data.activeMeta.name),
      imageUrl: '/images/share-cover.png'
    };
  }
});