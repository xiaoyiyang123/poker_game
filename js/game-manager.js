/**
 * 游戏逻辑模块
 */
const gameManager = {
    // 初始化
    init: function() {
        utils.debugLog('游戏逻辑模块初始化...');
        
        // 设置游戏相关的事件监听
        this.setupGameListeners();
        
        return this;
    },
    
    // 设置游戏事件监听
    setupGameListeners: function() {
        // 游戏初始化失败
        socketManager.on('game_init_failed', function(data) {
            utils.debugLog(`游戏初始化失败: ${JSON.stringify(data)}`);
            alert(data.msg);
            // 启用开始游戏按钮
            const initBtn = document.getElementById('initGameBtn');
            if (initBtn) {
                initBtn.disabled = false;
                initBtn.textContent = '开始游戏';
            }
        });
        
        // 操作失败
        socketManager.on('action_failed', function(data) {
            utils.debugLog(`操作失败: ${JSON.stringify(data)}`);
            alert(data.msg);
        });
        
        // 下一回合失败
        socketManager.on('next_round_failed', function(data) {
            utils.debugLog(`下一回合失败: ${JSON.stringify(data)}`);
            alert(data.msg);
        });
        
        // 游戏重置成功
        socketManager.on('reset_success', function(data) {
            utils.debugLog(`游戏重置成功: ${JSON.stringify(data)}`);
            alert(data.msg);
            window.location.reload();
        });
        
        // 玩家亮牌事件
        socketManager.on('card_revealed', function(data) {
            utils.debugLog(`收到card_revealed事件: ${JSON.stringify(data)}`);
            
            if (data.code === 200) {
                // 如果有玩家亮牌，更新游戏状态
                if (roomManager.roomId && uiManager.gameEnded) {
                    utils.debugLog(`玩家 ${data.player_name} 亮出了牌`);
                }
            } else if (data.code === 400) {
                alert(data.msg);
            }
        });
    },
    
    // 初始化游戏（房主操作）
    initGame: function() {
        const roomInfo = roomManager.getRoomInfo();
        
        if (!roomInfo.isHost) {
            alert('只有房主可以开始游戏！');
            return;
        }
        
        const maxPlayers = parseInt(utils.getElementValue('maxPlayers'));
        const humanCount = roomInfo.players.length;
        
        utils.debugLog(`初始化游戏: 最大玩家=${maxPlayers}, 人类玩家=${humanCount}`);
        
        // 再次验证玩家数量
        if (maxPlayers < 2) {
            alert('总玩家数必须至少为2！');
            return;
        }
        
        // 检查是否至少有一名人类玩家
        if (humanCount < 1) {
            alert('至少需要一名人类玩家！');
            return;
        }
        
        // 禁用按钮，防止重复点击
        const initBtn = document.getElementById('initGameBtn');
        initBtn.disabled = true;
        initBtn.textContent = '正在开始游戏...';
        
        utils.debugLog('发送init_game事件');
        
        // 添加超时处理
        const timeout = setTimeout(() => {
            alert('游戏开始超时，请重试！');
            initBtn.disabled = false;
            initBtn.textContent = '开始游戏';
            utils.debugLog('游戏开始超时');
        }, 10000);
        
        socketManager.emit('init_game', {
            room_id: roomInfo.roomId
        });
        
        // 在接收到响应后清除超时
        socketManager.once('game_inited', function() {
            clearTimeout(timeout);
            utils.debugLog('清除游戏开始超时');
        });
        
        socketManager.once('game_init_failed', function() {
            clearTimeout(timeout);
            initBtn.disabled = false;
            initBtn.textContent = '开始游戏';
            utils.debugLog('游戏初始化失败，清除超时');
        });
    },
    
    // 弃牌
    fold: function() {
        utils.debugLog('执行弃牌操作');
        this.executeAction('fold', 0);
    },
    
    // 过牌
    check: function() {
        utils.debugLog('执行过牌操作');
        this.executeAction('check', 0);
    },
    
    // 下注
    bet: function() {
        const betAmount = parseInt(utils.getElementValue('betAmount'));
        utils.debugLog(`执行下注操作: ${betAmount}`);
        
        const gameState = uiManager.getGameState();
        if (isNaN(betAmount) || betAmount < gameState.bbAmount) {
            alert(`下注金额不能小于1BB（${gameState.bbAmount}金币）！`);
            return;
        }
        this.executeAction('bet', betAmount);
    },
    
    // 跟注
    call: function() {
        const gameState = uiManager.getGameState();
        utils.debugLog(`执行跟注操作: ${gameState.lastBetAmount}`);
        this.executeAction('call', gameState.lastBetAmount);
    },
    
    // 加注
    raiseBet: function() {
        const raiseAmount = parseInt(utils.getElementValue('raiseAmount'));
        utils.debugLog(`执行加注操作: ${raiseAmount}`);
        
        const gameState = uiManager.getGameState();
        if (isNaN(raiseAmount) || raiseAmount <= gameState.lastBetAmount) {
            alert(`加注金额必须大于当前下注（${gameState.lastBetAmount}金币）！`);
            return;
        }
        this.executeAction('raise', raiseAmount);
    },
    
    // 执行玩家操作
    executeAction: function(action, amount) {
        const roomInfo = roomManager.getRoomInfo();
        
        if (!roomInfo.roomId || !roomInfo.nickname) {
            alert('请先加入房间！');
            return;
        }
        
        utils.debugLog(`发送player_action: ${action}, ${amount}`);
        
        socketManager.emit('player_action', {
            room_id: roomInfo.roomId,
            player_name: roomInfo.nickname,
            action: action,
            amount: amount
        });
    },
    
    // 进入下一阶段
    nextRound: function() {
        const roomInfo = roomManager.getRoomInfo();
        
        if (!roomInfo.roomId) {
            alert('请先加入房间！');
            return;
        }
        
        utils.debugLog('发送next_round事件');
        
        socketManager.emit('next_round', {
            room_id: roomInfo.roomId
        });
    },
    
    // 重置游戏
    resetGame: function() {
        const roomInfo = roomManager.getRoomInfo();
        
        if (!roomInfo.roomId || !roomInfo.isHost) {
            alert('只有房主可以重置游戏！');
            return;
        }
        
        utils.debugLog('发送reset_game事件');
        
        socketManager.emit('reset_game', {
            room_id: roomInfo.roomId
        });
    },
    
    // 亮出单张牌
    revealCard: function(cardIndex) {
        const roomInfo = roomManager.getRoomInfo();
        const gameState = uiManager.getGameState();
        
        if (!roomInfo.roomId || !roomInfo.nickname || !gameState.gameEnded) {
            alert('游戏未结束，不能亮牌！');
            return;
        }
        
        utils.debugLog(`亮出第${cardIndex + 1}张牌`);
        
        socketManager.emit('reveal_card', {
            room_id: roomInfo.roomId,
            player_name: roomInfo.nickname,
            card_index: cardIndex
        });
        
        // 更新本地状态
        uiManager.setRevealedCard(cardIndex, true);
    },
    
    // 亮出所有牌
    revealAllCards: function() {
        const roomInfo = roomManager.getRoomInfo();
        const gameState = uiManager.getGameState();
        
        if (!roomInfo.roomId || !roomInfo.nickname || !gameState.gameEnded) {
            alert('游戏未结束，不能亮牌！');
            return;
        }
        
        utils.debugLog(`亮出所有牌`);
        
        socketManager.emit('reveal_all_cards', {
            room_id: roomInfo.roomId,
            player_name: roomInfo.nickname
        });
        
        // 更新本地状态
        uiManager.setRevealedCard(0, true);
        uiManager.setRevealedCard(1, true);
    },
    
    // 隐藏所有牌
    hideAllCards: function() {
        const roomInfo = roomManager.getRoomInfo();
        const gameState = uiManager.getGameState();
        
        if (!roomInfo.roomId || !roomInfo.nickname || !gameState.gameEnded) {
            alert('游戏未结束！');
            return;
        }
        
        utils.debugLog(`隐藏所有牌`);
        
        socketManager.emit('hide_all_cards', {
            room_id: roomInfo.roomId,
            player_name: roomInfo.nickname
        });
        
        // 更新本地状态
        uiManager.setRevealedCard(0, false);
        uiManager.setRevealedCard(1, false);
    },
    
    // 离开游戏
    leaveGame: function() {
        roomManager.leaveRoom();
    }
};

// 导出到全局
window.gameManager = gameManager;