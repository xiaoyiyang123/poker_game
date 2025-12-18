/**
 * 房间管理模块
 */
const roomManager = {
    roomId: '',
    nickname: '',
    isHost: false,
    roomPlayers: [],
    
    // 初始化
    init: function() {
        utils.debugLog('房间管理模块初始化...');
        this.loadLocalIP();
        return this;
    },
    
    // 加载本地IP
    loadLocalIP: function() {
        fetch('/api/get_local_ip')
            .then(res => {
                utils.debugLog(`获取IP响应状态: ${res.status}`);
                return res.json();
            })
            .then(data => {
                utils.debugLog(`获取IP响应数据: ${JSON.stringify(data)}`);
                if (data.code === 200) {
                    utils.setElementText('localIp', 
                        `本机局域网地址：${data.local_ip}:5000（其他玩家需连接此地址）`);
                }
            })
            .catch(err => {
                utils.debugLog(`获取IP失败: ${err}`);
            });
    },
    
    // 创建房间
    createRoom: function() {
        this.nickname = utils.getElementValue('nickname') || '玩家' + Math.floor(Math.random() * 900 + 100);
        const maxPlayers = parseInt(utils.getElementValue('maxPlayers'));
        const bbAmount = parseInt(utils.getElementValue('bbAmountRoom'));
        
        utils.debugLog(`创建房间: 昵称=${this.nickname}, 最大玩家=${maxPlayers}, BB=${bbAmount}`);
        
        if (!this.nickname) {
            utils.showError('请输入昵称！');
            return;
        }
        
        if (maxPlayers < 2 || maxPlayers > 9) {
            utils.showError('总玩家数必须在2-9之间！');
            return;
        }
        
        if (bbAmount < 1 || bbAmount > 100) {
            utils.showError('BB金额必须在1-100之间！');
            return;
        }

        // 添加创建中的提示
        const roomInfoEl = document.getElementById('roomInfo');
        roomInfoEl.textContent = '正在创建房间，请稍候...';
        roomInfoEl.style.color = '#ffcc00';
        
        utils.debugLog(`发送create_room事件`);
        
        socketManager.emit('create_room', {
            nickname: this.nickname,
            max_players: maxPlayers,
            bb_amount: bbAmount
        });
    },
    
    // 加入房间
    joinRoom: function() {
        this.roomId = utils.getElementValue('roomIdInput');
        this.nickname = utils.getElementValue('nickname') || '玩家' + Math.floor(Math.random() * 900 + 100);
        
        utils.debugLog(`加入房间: 房间号=${this.roomId}, 昵称=${this.nickname}`);
        
        if (!this.roomId) {
            utils.showError('请输入房间号！');
            return;
        }
        
        if (!this.nickname) {
            utils.showError('请输入昵称！');
            return;
        }

        // 添加加入中的提示
        const roomInfoEl = document.getElementById('roomInfo');
        roomInfoEl.textContent = `正在加入房间 ${this.roomId}，请稍候...`;
        roomInfoEl.style.color = '#ffcc00';

        utils.debugLog(`发送join_room事件`);
        
        socketManager.emit('join_room', {
            room_id: this.roomId,
            nickname: this.nickname
        });

        // 显示游戏初始化界面
        uiManager.showGameUI();
    },
    
    // 更新玩家列表
    updatePlayerList: function() {
        const playerListEl = document.getElementById('playerList');
        const roomStatusEl = document.getElementById('roomStatus');
        const initGameBtn = document.getElementById('initGameBtn');
        const initHint = document.getElementById('initHint');
        
        // 清空玩家列表
        playerListEl.innerHTML = '';
        
        if (this.roomPlayers.length === 0) {
            playerListEl.innerHTML = '<p>暂无玩家</p>';
            return;
        }
        
        // 显示所有玩家
        this.roomPlayers.forEach(player => {
            const playerItem = document.createElement('div');
            playerItem.className = 'player-item';
            playerItem.innerHTML = `
                <span>${player.name}</span>
                <span>${player.is_host ? '👑 房主' : '👤 玩家'}</span>
            `;
            playerListEl.appendChild(playerItem);
        });
        
        // 更新状态和按钮
        const maxPlayers = parseInt(utils.getElementValue('maxPlayers')) || 4;
        const humanCount = this.roomPlayers.length;
        const aiCount = Math.max(0, maxPlayers - humanCount);
        
        utils.setElementText('roomStatus', `当前玩家：${humanCount}人，AI：${aiCount}人，总玩家数：${maxPlayers}人`);
        
        // 检查是否可以开始游戏（至少2名玩家）
        if (maxPlayers >= 2) {
            utils.enableElement('initGameBtn');
            utils.setElementText('initHint', `可以开始游戏！系统将添加 ${aiCount} 个AI玩家`);
            initHint.style.color = '#00ff00';
        } else {
            utils.disableElement('initGameBtn');
            utils.setElementText('initHint', '至少需要2名玩家（包括AI）才能开始游戏');
            initHint.style.color = '#ff4444';
        }
    },
    
    // 离开房间
    leaveRoom: function() {
        if (this.roomId && this.nickname) {
            socketManager.emit('leave_room', {
                room_id: this.roomId,
                nickname: this.nickname
            });
        }
    },
    
    // 获取房间信息
    getRoomInfo: function() {
        return {
            roomId: this.roomId,
            nickname: this.nickname,
            isHost: this.isHost,
            players: this.roomPlayers
        };
    },
    
    // 设置房间信息
    setRoomInfo: function(roomId, nickname, isHost) {
        this.roomId = roomId;
        this.nickname = nickname;
        this.isHost = isHost;
    },
    
    // 设置玩家列表
    setPlayers: function(players) {
        this.roomPlayers = players;
    }
};

// 导出到全局
window.roomManager = roomManager;