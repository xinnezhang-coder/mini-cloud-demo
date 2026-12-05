const ai = require('../../utils/ai');

function makeId(prefix) {
  return prefix + '-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 8);
}

function createSessionId() {
  return 'wx-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10);
}

Page({
  data: {
    sessionId: '',
    messages: [],
    input: '',
    loading: false,
    error: '',
    scrollInto: '',
    modeLabel: '正在连接 AI 服务',
    quickPrompts: [
      '我写了一篇 Python 学习经验的文章，应该放在哪个分类？',
      '一篇周末散步的生活随笔放哪里？',
      '数据库设计笔记应该归到哪一类？'
    ]
  },

  onLoad() {
    this.setData({ sessionId: createSessionId() });
    this.addGreeting();
    this.checkService();
  },

  checkService() {
    const page = this;
    ai.health()
      .then(function (result) {
        if (result.mock_mode) {
          page.setData({ modeLabel: '本地模拟模式 · 工具链路' });
        } else if (result.llm_configured) {
          page.setData({ modeLabel: '真实模型 · 工具调用' });
        } else {
          page.setData({ modeLabel: 'AI 服务未配置 API Key' });
        }
      })
      .catch(function () {
        page.setData({ modeLabel: 'AI 服务未连接' });
      });
  },

  addGreeting() {
    const message = {
      id: makeId('ai'),
      role: 'assistant',
      content: '你好，我是云笺 AI 助手。你可以把文章主题或内容发给我，我会调用分类工具，帮你判断应该放在技术学习、生活随笔、学习笔记还是其他。',
      toolCalled: false
    };
    this.setData({
      messages: [message],
      scrollInto: message.id
    });
  },

  onInput(event) {
    this.setData({ input: event.detail.value });
  },

  onSend() {
    this.sendMessage();
  },

  onQuickTap(event) {
    const question = event.currentTarget.dataset.question;
    if (!question) return;
    this.setData({ input: '' });
    this.sendMessage(question);
  },

  async sendMessage(preset) {
    if (this.data.loading) return;

    const text = String(preset !== undefined ? preset : this.data.input || '').trim();
    if (!text) {
      wx.showToast({ title: '先输入一个问题', icon: 'none' });
      return;
    }

    const sessionId = this.data.sessionId || createSessionId();
    const userMessage = {
      id: makeId('user'),
      role: 'user',
      content: text
    };

    this.setData({
      sessionId: sessionId,
      input: '',
      error: '',
      loading: true,
      messages: this.data.messages.concat(userMessage),
      scrollInto: userMessage.id
    });

    try {
      const result = await ai.agentChat(sessionId, text);
      const calls = result.tool_calls || [];
      const firstCall = calls[0] || {};
      const toolResult = firstCall.result || {};
      const assistantMessage = {
        id: makeId('ai'),
        role: 'assistant',
        content: result.reply || 'AI 没有返回内容，请再试一次。',
        toolCalled: !!result.tool_called,
        toolName: firstCall.name || '',
        toolCategory: toolResult.category || ''
      };

      this.setData({
        messages: this.data.messages.concat(assistantMessage),
        loading: false,
        scrollInto: assistantMessage.id
      });
    } catch (error) {
      this.setData({
        loading: false,
        error: (error && error.message) || 'AI 服务暂时不可用，请稍后重试。'
      });
    }
  },

  onClear() {
    if (this.data.loading) return;
    const page = this;
    wx.showModal({
      title: '清空对话',
      content: '清空当前会话的上下文？之后的提问会从新的会话开始。',
      confirmText: '清空',
      confirmColor: '#2F6F5E',
      cancelText: '取消',
      success(result) {
        if (!result.confirm) return;
        const oldSession = page.data.sessionId;
        const newSession = createSessionId();
        page.setData({
          sessionId: newSession,
          messages: [],
          input: '',
          error: '',
          loading: false,
          scrollInto: ''
        });
        page.addGreeting();
        ai.clearSession(oldSession).catch(function (error) {
          console.warn('[ai-assistant] clear session failed:', error);
        });
      }
    });
  },

  onPullDownRefresh() {
    wx.stopPullDownRefresh();
  }
});