/**
 * 工具函数模块
 */
const utils = {
    // 全局变量
    debugLogs: [],
    
    // 花色符号映射
    suitSymbolMap: {
        '红桃': '♥',
        '方块': '♦',
        '黑桃': '♠',
        '梅花': '♣',
        '背面': ''
    },
    
    // 回合映射
    roundMap: {
        1: "翻牌前",
        1.1: "翻牌后",
        2: "转牌前",
        2.1: "转牌后",
        3: "河牌前",
        3.1: "河牌后"
    },
    
    // 初始化
    init: function() {
        console.log('工具模块初始化完成');
    },
    
    // 调试日志
    debugLog: function(message) {
        const timestamp = new Date().toLocaleTimeString();
        const logMessage = `[${timestamp}] ${message}`;
        this.debugLogs.push(logMessage);
        if (this.debugLogs.length > 20) this.debugLogs.shift();
        
        const debugInfo = document.getElementById('debugInfo');
        if (debugInfo && debugInfo.style.display !== 'none') {
            debugInfo.innerHTML = this.debugLogs.join('<br>');
            debugInfo.scrollTop = debugInfo.scrollHeight;
        }
        
        console.log(logMessage);
    },
    
    // 显示错误
    showError: function(message) {
        this.debugLog(`显示错误: ${message}`);
        const errorEl = document.getElementById('errorMessage');
        if (errorEl) {
            errorEl.textContent = message;
            errorEl.classList.remove('hidden');
            setTimeout(() => {
                errorEl.classList.add('hidden');
            }, 5000);
        } else {
            alert(message);
        }
    },
    
    // 生成扑克卡片HTML
    getCardHtml: function(card, isRevealed = false) {
        const suitSymbol = this.suitSymbolMap[card.suit] || '?';
        const revealedClass = isRevealed ? 'revealed-card' : '';
        return `
            <div class="poker-card ${card.color_class} ${revealedClass}">
                <div class="card-num ${card.color_class}">${card.display_val}</div>
                <div class="card-suit ${card.color_class}">${suitSymbol}</div>
                <div class="card-num bottom ${card.color_class}">${card.display_val}</div>
            </div>
        `;
    },
    
    // 生成扑克卡片DOM元素
    getCardElement: function(card) {
        const cardDiv = document.createElement('div');
        cardDiv.className = `poker-card ${card.color_class}`;
        
        const numTop = document.createElement('div');
        numTop.className = `card-num ${card.color_class}`;
        numTop.textContent = card.display_val;

        const suit = document.createElement('div');
        suit.className = `card-suit ${card.color_class}`;
        suit.textContent = this.suitSymbolMap[card.suit] || '?';

        const numBottom = document.createElement('div');
        numBottom.className = `card-num bottom ${card.color_class}`;
        numBottom.textContent = card.display_val;

        cardDiv.appendChild(numTop);
        cardDiv.appendChild(suit);
        cardDiv.appendChild(numBottom);
        
        return cardDiv;
    },
    
    // 格式化回合信息
    formatRoundInfo: function(round) {
        return this.roundMap[round] || `回合 ${round}`;
    },
    
    // 获取元素值
    getElementValue: function(id) {
        const element = document.getElementById(id);
        return element ? element.value.trim() : '';
    },
    
    // 设置元素值
    setElementValue: function(id, value) {
        const element = document.getElementById(id);
        if (element) {
            element.value = value;
        }
    },
    
    // 显示/隐藏元素
    showElement: function(id) {
        const element = document.getElementById(id);
        if (element) {
            element.classList.remove('hidden');
        }
    },
    
    hideElement: function(id) {
        const element = document.getElementById(id);
        if (element) {
            element.classList.add('hidden');
        }
    },
    
    // 启用/禁用元素
    enableElement: function(id) {
        const element = document.getElementById(id);
        if (element) {
            element.disabled = false;
        }
    },
    
    disableElement: function(id) {
        const element = document.getElementById(id);
        if (element) {
            element.disabled = true;
        }
    },
    
    // 设置元素文本
    setElementText: function(id, text) {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = text;
        }
    }
};

// 导出到全局
window.utils = utils;