/**
 * 界面渲染模块
 */
const uiManager = {
    // 全局状态
    currentRound: 1,
    bbAmount: 1,
    lastBetAmount: 0,
    isBetInRound: false,
    myRevealedCards: [false, false],
    gameEnded: false,
    
    // 初始化
    init: function() {
        utils.debugLog('界面渲染模块初始化...');
        
        // 设置Socket事件监听
        this.setupSocketListeners();
        
        return this;
    },
    
    // 设置Socket事件监听
    setupSocketListeners: function() {
        // 房间创建成功
        socketManager.on('room_created', function(data) {
            utils.debugLog(`收到room_created事件: ${JSON.stringify(data)}`);
            
            if (data.code === 200) {
                roomManager.setRoomInfo(data.room_id, data.nickname, true);
                roomManager.setPlayers(data.players || []);
                
                // 更新房间信息显示
                const roomInfoEl = document.getElementById('roomInfo');
                roomInfoEl.textContent = 
                    `✅ 房间创建成功！房间号：${data.room_id}（房主：${data.nickname}）`;
                roomInfoEl.style.color = '#00ff00';
                
                roomManager.updatePlayerList();
                
                utils.debugLog(`房间创建成功: ${data.room_id}, 玩家: ${roomManager.roomPlayers.map(p => p.name).join(', ')}`);
                
                // 弹窗确认房间创建
                const confirmMessage = `房间创建成功！\n\n房间号：${data.room_id}\n房主：${data.nickname}\n总玩家数：${data.max_players}\n\n请将房间号告诉其他玩家\n确定要开始游戏吗？`;
                
                if (confirm(confirmMessage)) {
                    uiManager.showGameUI();
                }
            } else if (data.code === 400) {
                utils.showError(data.msg);
            } else {
                utils.showError('创建房间失败：' + (data.msg || '未知错误'));
            }
        });
        
        // 新玩家加入
        socketManager.on('player_joined', function(data) {
            utils.debugLog(`新玩家加入: ${JSON.stringify(data)}`);
            
            if (data.code === 200) {
                const roomInfoEl = document.getElementById('roomInfo');
                roomInfoEl.textContent = 
                    `🟢 ${data.nickname} 加入房间！当前玩家：${data.players.map(p => p.name).join(', ')}`;
                roomInfoEl.style.color = '#00ff9d';
                
                roomManager.setPlayers(data.players);
                roomManager.updatePlayerList();
            }
        });
        
        // 玩家离开房间
        socketManager.on('player_left', function(data) {
            utils.debugLog(`玩家离开: ${JSON.stringify(data)}`);
            
            const roomInfoEl = document.getElementById('roomInfo');
            roomInfoEl.textContent = 
                `🔴 ${data.nickname} 离开房间！当前玩家：${data.players.map(p => p.name).join(', ')}`;
            roomInfoEl.style.color = '#ff4444';
            
            if (data.players) {
                roomManager.setPlayers(data.players);
                roomManager.updatePlayerList();
            }
        });
        
        // 游戏初始化成功
        socketManager.on('game_inited', function(data) {
            utils.debugLog(`收到game_inited事件`);
            
            if (data.code === 200) {
                // 恢复按钮状态
                const initBtn = document.getElementById('initGameBtn');
                if (initBtn) {
                    initBtn.disabled = false;
                    initBtn.textContent = '开始游戏';
                }
                
                uiManager.updateGameState(data.game_state);
                uiManager.showGameBoard();
                
                // 显示游戏信息
                alert(`游戏开始成功！\n人类玩家：${data.human_count}人\nAI玩家：${data.ai_count}人\n总玩家数：${data.human_count + data.ai_count}人`);
                
                utils.debugLog(`游戏开始成功！人类玩家: ${data.human_count}, AI玩家: ${data.ai_count}`);
            }
        });
        
        // 操作成功
        socketManager.on('action_success', function(data) {
            utils.debugLog(`收到action_success事件`);
            
            if (data.code === 200) {
                uiManager.updateGameState(data.game_state);
                // 检查是否所有玩家已行动
                const allActed = data.game_state.players.every(p => p.has_acted || p.is_folded);
                if (allActed) {
                    utils.showElement('nextRoundBtn');
                }
            }
        });
        
        // 下一回合成功
        socketManager.on('next_round_success', function(data) {
            utils.debugLog(`下一回合成功`);
            
            if (data.code === 200) {
                utils.hideElement('nextRoundBtn');
                uiManager.updateGameState(data.game_state);
            }
        });
    },
    
    // 显示游戏UI
    showGameUI: function() {
        utils.debugLog(`显示游戏UI, isHost: ${roomManager.isHost}, nickname: ${roomManager.nickname}`);
        
        utils.hideElement('roomManager');
        utils.showElement('gameHeader');
        utils.showElement('initArea');
        
        // 更新房间状态显示
        const roomStatusEl = document.getElementById('roomStatus');
        const initBtn = document.getElementById('initGameBtn');
        const initHint = document.getElementById('initHint');
        
        if (roomManager.isHost) {
            utils.setElementText('roomStatus', '您是该房间的房主，可以开始游戏');
            utils.enableElement('initGameBtn');
            initBtn.style.display = 'block';
            utils.setElementText('initHint', '点击"开始游戏"按钮开始游戏');
        } else {
            utils.setElementText('roomStatus', '您已加入房间，等待房主开始游戏');
            initBtn.style.display = 'none';
            utils.setElementText('initHint', '等待房主开始游戏...');
        }
    },
    
    // 显示游戏主界面
    showGameBoard: function() {
        utils.hideElement('initArea');
        utils.showElement('communityArea');
        utils.showElement('playersArea');
        utils.showElement('actionArea');
    },
    
    // 更新游戏状态
    updateGameState: function(gameState) {
        utils.debugLog(`更新游戏状态，回合: ${gameState.current_round}, 底池: ${gameState.total_pot}`);
        
        // 更新全局状态
        this.currentRound = gameState.current_round;
        this.lastBetAmount = gameState.last_bet_amount;
        this.isBetInRound = gameState.is_bet_in_round;
        this.bbAmount = gameState.bb_amount;
        this.gameEnded = gameState.game_over || false;
        
        // 更新回合信息
        this.updateRoundInfo(gameState);
        // 渲染玩家
        this.renderPlayers(
            gameState.players,
            gameState.small_blind_pos,
            gameState.big_blind_pos,
            gameState.current_actor_pos,
            gameState.revealed_cards || {}
        );
        // 渲染公共牌
        this.renderCommunityCards(gameState.community_cards);
        // 更新跟注金额
        this.updateCallAmount();
        
        // 检查游戏是否结束
        if (gameState.game_over) {
            utils.debugLog('游戏结束');
            this.showGameResult(gameState);
            // 重置亮牌状态
            this.myRevealedCards = [false, false];
            this.updateRevealButtons();
        }
    },
    
    // 渲染玩家信息
    renderPlayers: function(players, smallBlindPos, bigBlindPos, currentActorPos, revealedCards = {}) {
        const playersArea = document.getElementById('playersArea');
        playersArea.innerHTML = '';
        
        players.forEach((player, index) => {
            const playerCard = document.createElement('div');
            playerCard.className = 'player-card';
            if (index === currentActorPos) {
                playerCard.classList.add('current-actor');
            }
            
            // 盲注标签
            let blindTag = '';
            if (index === smallBlindPos) {
                blindTag = '<div class="blind-tag small-blind">小盲</div>';
            } else if (index === bigBlindPos) {
                blindTag = '<div class="blind-tag big-blind">大盲</div>';
            }
            
            // 玩家头部
            let playerHeader = `<h4>${player.name} 
                <span class="player-coins">金币：${player.coins}</span>
            </h4>`;
            if (player.is_folded) {
                playerHeader = `<h4>${player.name} 
                    <span class="player-coins">金币：${player.coins}</span>
                    <span class="player-fold">已弃牌</span>
                </h4>`;
            }
            
            // 玩家手牌 - 根据亮牌状态显示
            let handCards = '<div class="card-group">';
            player.hand.forEach((card, cardIndex) => {
                // 检查是否亮牌
                const playerRevealedCards = revealedCards[player.name] || [];
                const isCardRevealed = playerRevealedCards.includes(cardIndex);
                
                // 如果是自己的牌或者牌已亮出，显示真实牌；否则显示背面
                if (player.name === roomManager.nickname || isCardRevealed || this.gameEnded) {
                    handCards += utils.getCardHtml(card, isCardRevealed);
                } else {
                    // 显示背面牌
                    handCards += `
                        <div class="poker-card black">
                            <div class="card-num black">?</div>
                            <div class="card-suit black">?</div>
                            <div class="card-num bottom black">?</div>
                        </div>
                    `;
                }
            });
            handCards += '</div>';
            
            // 玩家下注信息
            let betInfo = `<div class="player-bet">本轮下注：${player.round_bet || 0} | 累计下注：${player.bet_total || 0}</div>`;
            if (player.has_acted) {
                betInfo += `<div class="player-acted">本轮已行动</div>`;
            }
            
            // 亮牌状态显示
            if (this.gameEnded && player.name !== roomManager.nickname) {
                const playerRevealedCards = revealedCards[player.name] || [];
                if (playerRevealedCards.length > 0) {
                    betInfo += `<div class="player-acted">已亮出 ${playerRevealedCards.length} 张牌</div>`;
                }
            }
            
            playerCard.innerHTML = blindTag + playerHeader + handCards + betInfo;
            playersArea.appendChild(playerCard);
        });
    },
    
    // 渲染公共牌
    renderCommunityCards: function(cards) {
        const communityCards = document.getElementById('communityCards');
        communityCards.innerHTML = '';
        
        if (!cards || cards.length === 0) {
            communityCards.innerHTML = '<p style="color: #fff;">暂无公共牌</p>';
            return;
        }
        
        cards.forEach(card => {
            communityCards.appendChild(utils.getCardElement(card));
        });
    },
    
    // 更新回合信息
    updateRoundInfo: function(data) {
        utils.setElementText('roundInfo', `当前回合：${utils.formatRoundInfo(data.current_round)}`);
        utils.setElementText('totalPot', data.total_pot);
    },
    
    // 更新跟注金额
    updateCallAmount: function() {
        utils.setElementValue('callAmount', this.lastBetAmount);
        utils.setElementText('callAmount', this.lastBetAmount);
        
        const checkBtn = document.getElementById('checkBtn');
        const betBtn = document.getElementById('betBtn');
        const callBtn = document.getElementById('callBtn');
        const raiseBtn = document.getElementById('raiseBtn');
        
        if (checkBtn) checkBtn.disabled = this.isBetInRound;
        if (betBtn) betBtn.disabled = this.isBetInRound;
        if (callBtn) callBtn.disabled = !this.isBetInRound;
        if (raiseBtn) raiseBtn.disabled = !this.isBetInRound;
    },
    
    // 显示游戏结果
    showGameResult: function(data) {
        utils.hideElement('actionArea');
        utils.showElement('resultArea');
        
        let winnerInfo = document.getElementById('winnerInfo');
        if (data.winner) {
            utils.setElementText('winnerInfo', 
                `🏆 获胜者：${data.winner.name} | 最终金币：${data.winner.coins} | 牌型：${data.winner.best_hand_rank || '高牌'}`);
        } else {
            utils.setElementText('winnerInfo', '🤷 无获胜者（所有玩家已弃牌）');
        }
        
        // 显示亮牌按钮区域
        utils.showElement('showCardButtons');
        utils.showElement('revealInstruction');
        
        // 更新亮牌按钮状态
        this.updateRevealButtons();
    },
    
    // 更新亮牌按钮状态
    updateRevealButtons: function() {
        const buttons = document.querySelectorAll('.show-card-btn');
        if (buttons.length >= 4) {
            buttons[0].disabled = this.myRevealedCards[0];
            buttons[1].disabled = this.myRevealedCards[1];
            
            if (this.myRevealedCards[0] && this.myRevealedCards[1]) {
                buttons[2].disabled = true;
            } else {
                buttons[2].disabled = false;
            }
            
            if (!this.myRevealedCards[0] && !this.myRevealedCards[1]) {
                buttons[3].disabled = true;
            } else {
                buttons[3].disabled = false;
            }
        }
    },
    
    // 设置亮牌状态
    setRevealedCard: function(index, revealed) {
        if (index >= 0 && index < this.myRevealedCards.length) {
            this.myRevealedCards[index] = revealed;
            this.updateRevealButtons();
        }
    },
    
    // 获取游戏状态
    getGameState: function() {
        return {
            currentRound: this.currentRound,
            bbAmount: this.bbAmount,
            lastBetAmount: this.lastBetAmount,
            isBetInRound: this.isBetInRound,
            gameEnded: this.gameEnded
        };
    }
};

// 导出到全局
window.uiManager = uiManager;