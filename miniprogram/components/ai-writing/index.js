const ai = require('../../utils/ai');

Component({
  properties: {
    content: {
      type: String,
      value: '',
      observer(newValue, oldValue) {
        // 正文一变，旧建议就不再对应当前文章，主动清掉，避免误用。
        if (oldValue !== undefined && newValue !== oldValue) {
          this.setData({
            titles: [],
            summary: '',
            polished: '',
            error: '',
            mock: false
          });
        }
      }
    }
  },

  data: {
    busyType: '',
    titles: [],
    summary: '',
    polished: '',
    error: '',
    mock: false
  },

  methods: {
    currentContent() {
      return String(this.data.content || '').trim();
    },

    ensureContent() {
      const content = this.currentContent();
      if (!content) {
        wx.showToast({ title: '请先写一点正文，再让 AI 帮忙', icon: 'none' });
        return '';
      }
      return content;
    },

    setError(error) {
      const message = (error && error.message) || 'AI 服务暂时不可用，请稍后重试。';
      this.setData({ error: message, busyType: '' });
    },

    onGenerateTitles() {
      if (this.data.busyType) return;
      const content = this.ensureContent();
      if (!content) return;

      this.setData({ busyType: 'title', error: '', titles: [] });
      ai.generateTitle(content)
        .then((result) => {
          this.setData({
            titles: result.titles || [],
            mock: !!result.mock,
            busyType: ''
          });
        })
        .catch((error) => this.setError(error));
    },

    onGenerateSummary() {
      if (this.data.busyType) return;
      const content = this.ensureContent();
      if (!content) return;

      this.setData({ busyType: 'summary', error: '', summary: '' });
      ai.generateSummary(content)
        .then((result) => {
          this.setData({
            summary: result.summary || '',
            mock: !!result.mock,
            busyType: ''
          });
        })
        .catch((error) => this.setError(error));
    },

    onPolish() {
      if (this.data.busyType) return;
      const content = this.ensureContent();
      if (!content) return;

      this.setData({ busyType: 'polish', error: '', polished: '' });
      ai.polish(content)
        .then((result) => {
          this.setData({
            polished: result.polished || '',
            mock: !!result.mock,
            busyType: ''
          });
        })
        .catch((error) => this.setError(error));
    },

    onUseTitle(event) {
      const title = event.currentTarget.dataset.title;
      if (!title) return;
      this.triggerEvent('applytitle', { title: title });
      wx.showToast({ title: '已填入标题', icon: 'success' });
    },

    onUseSummary() {
      if (!this.data.summary) return;
      this.triggerEvent('applysummary', { summary: this.data.summary });
      wx.showToast({ title: '已填入摘要', icon: 'success' });
    },

    onApplyPolish() {
      if (!this.data.polished) return;
      const page = this;
      wx.showModal({
        title: '替换正文',
        content: 'AI 润色结果将覆盖当前正文。原文不会自动保留，是否继续？',
        confirmText: '替换',
        cancelText: '保留原文',
        confirmColor: '#2F6F5E',
        success(result) {
          if (!result.confirm) return;
          page.triggerEvent('applycontent', { content: page.data.polished });
          wx.showToast({ title: '已替换正文', icon: 'success' });
        }
      });
    },

    clearTitles() {
      this.setData({ titles: [] });
    },

    clearSummary() {
      this.setData({ summary: '' });
    },

    clearPolish() {
      this.setData({ polished: '' });
    }
  }
});