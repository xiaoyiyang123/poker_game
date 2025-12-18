/**
 * Socket连接管理模块
 */
const socketManager = {
    socket: null,
    
    // 事件处理器映射
    eventHandlers: {},
    
    // 初始化Socket连接
    init: function() {
        utils.debugLog('初始化Socket连接...');
        
        const serverUrl = window.location.origin;
        utils.debugLog(`连接服务器: ${serverUrl}`);
        
        this.socket = io.connect(serverUrl, {
            reconnection: true,
            reconnectionAttempts: 5,
            reconnectionDelay: 1000,
            timeout: 20000
        });
        
        // 设置基础事件监听
        this.setupBaseListeners();
        
        return this;
    },
    
    // 设置基础事件监听
    setupBaseListeners: function() {
        // 连接成功
        this.socket.on('connect', function() {
            utils.debugLog(`SocketIO连接成功！socket.id: ${socketManager.socket.id}`);
        });
        
        // 连接错误
        this.socket.on('connect_error', function(error) {
            utils.debugLog(`SocketIO连接错误: ${error}`);
            utils.showError('无法连接到服务器，请检查网络连接！');
        });
        
        // 重新连接
        this.socket.on('reconnect', function(attemptNumber) {
            utils.debugLog(`重新连接成功，尝试次数: ${attemptNumber}`);
        });
        
        // 连接成功消息
        this.socket.on('connected', function(data) {
            utils.debugLog(`服务器连接确认: ${data.msg}`);
        });
        
        // 断开连接
        this.socket.on('disconnect', function(reason) {
            utils.debugLog(`SocketIO断开连接: ${reason}`);
            if (reason === 'io server disconnect') {
                utils.showError('服务器断开连接，请刷新页面重试！');
            }
        });
    },
    
    // 注册事件处理器
    on: function(eventName, handler) {
        if (!this.eventHandlers[eventName]) {
            this.eventHandlers[eventName] = [];
        }
        this.eventHandlers[eventName].push(handler);
        
        // 注册到socket
        this.socket.on(eventName, function(data) {
            utils.debugLog(`收到 ${eventName} 事件: ${JSON.stringify(data).substring(0, 150)}...`);
            handler(data);
        });
    },
    
    // 发送事件
    emit: function(eventName, data) {
        utils.debugLog(`发送 ${eventName} 事件: ${JSON.stringify(data)}`);
        this.socket.emit(eventName, data);
    },
    
    // 一次性事件监听
    once: function(eventName, handler) {
        this.socket.once(eventName, handler);
    },
    
    // 断开连接
    disconnect: function() {
        if (this.socket) {
            this.socket.disconnect();
        }
    },
    
    // 获取Socket实例
    getSocket: function() {
        return this.socket;
    },
    
    // 检查是否连接
    isConnected: function() {
        return this.socket && this.socket.connected;
    }
};

// 导出到全局
window.socketManager = socketManager;