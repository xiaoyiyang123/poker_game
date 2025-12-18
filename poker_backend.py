"""后端服务：支持局域网联机的德州扑克游戏"""
import uuid
import random
import time
import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from poker_game import Game

# 初始化Flask和SocketIO
app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# 房间管理（存储所有联机房间信息）
rooms = {
    # 房间号: {
    #   "host": 房主昵称,
    #   "players": [{"name": 昵称, "is_human": True, "is_host": True/False}],
    #   "game": 游戏实例,
    #   "max_players": 最大玩家数（2-9）,
    #   "bb_amount": 大盲注金额,
    #   "revealed_cards": {玩家名: [已亮牌的索引]},
    #   "created_at": 创建时间戳
    # }
}

# ==================== 静态文件路由 ====================
@app.route('/')
def index():
    """根路径：重定向到index.html"""
    return send_from_directory('.', 'index.html')

@app.route('/poker_frontend.html')
def poker_frontend():
    """德州扑克主页面"""
    return send_from_directory('.', 'poker_frontend.html')

@app.route('/static/<path:filename>')
def serve_static(filename):
    """提供静态文件（CSS）"""
    return send_from_directory('static', filename)

@app.route('/js/<path:filename>')
def serve_js(filename):
    """提供JavaScript文件"""
    return send_from_directory('js', filename)

# ==================== WebSocket 事件 ====================
@socketio.on('connect')
def handle_connect():
    """客户端连接成功"""
    print(f"客户端已连接: {request.sid}")
    emit('connected', {"code": 200, "msg": "连接成功"})

@socketio.on('disconnect')
def handle_disconnect():
    """客户端断开连接"""
    print(f"客户端断开连接: {request.sid}")

@socketio.on('create_room')
def handle_create_room(data):
    """创建房间（房主）"""
    try:
        nickname = data.get('nickname', '玩家' + str(random.randint(100, 999)))
        max_players = int(data.get('max_players', 4))  # 总玩家数（含AI）
        bb_amount = int(data.get('bb_amount', 10))

        print(f"创建房间请求: 昵称={nickname}, 最大玩家={max_players}, BB={bb_amount}")

        # 验证参数
        if max_players < 2 or max_players > 9:
            emit('room_created', {"code": 400, "msg": "总玩家数必须在2-9之间"})
            return

        if bb_amount < 1 or bb_amount > 100:
            emit('room_created', {"code": 400, "msg": "BB金额必须在1-100之间"})
            return

        # 生成4位随机房间号
        room_id = str(random.randint(1000, 9999))
        while room_id in rooms:
            room_id = str(random.randint(1000, 9999))

        print(f"创建新房间: {room_id}")

        # 初始化房间
        rooms[room_id] = {
            "host": nickname,
            "players": [{"name": nickname, "is_human": True, "is_host": True}],
            "game": None,
            "max_players": max_players,
            "bb_amount": bb_amount,
            "revealed_cards": {},
            "created_at": time.time(),
            "sockets": set([request.sid])
        }

        # 房主加入房间
        join_room(room_id)

        print(f"房间 {room_id} 创建成功，当前玩家: {rooms[room_id]['players']}")

        # 返回房间信息给房主
        emit('room_created', {
            "code": 200,
            "room_id": room_id,
            "nickname": nickname,
            "max_players": max_players,
            "players": rooms[room_id]["players"]
        })

    except Exception as e:
        print(f"创建房间错误: {str(e)}")
        emit('room_created', {"code": 500, "msg": f"创建房间失败: {str(e)}"})

@socketio.on('join_room')
def handle_join_room(data):
    """加入房间（其他玩家）"""
    try:
        room_id = data.get('room_id')
        nickname = data.get('nickname', '玩家' + str(random.randint(100, 999)))

        print(f"加入房间请求: 房间号={room_id}, 昵称={nickname}")

        # 校验房间
        if room_id not in rooms:
            print(f"房间不存在: {room_id}")
            emit('join_failed', {"code": 404, "msg": "房间不存在"})
            return

        room = rooms[room_id]

        # 检查昵称是否重复
        if any(p['name'] == nickname for p in room['players']):
            print(f"昵称重复: {nickname}")
            emit('join_failed', {"code": 400, "msg": "该昵称已被使用，请更换昵称"})
            return

        # 检查房间是否已满
        current_human_count = len(room['players'])
        if current_human_count >= room['max_players']:
            print(f"房间已满: {room_id}, 当前人数={current_human_count}, 最大人数={room['max_players']}")
            emit('join_failed', {"code": 400, "msg": "房间已满"})
            return

        # 检查游戏是否已开始
        if room['game'] is not None:
            print(f"游戏已开始，无法加入: {room_id}")
            emit('join_failed', {"code": 400, "msg": "游戏已开始，无法加入"})
            return

        # 添加玩家
        room['players'].append({
            "name": nickname,
            "is_human": True,
            "is_host": False
        })

        # 加入房间
        join_room(room_id)
        room['sockets'].add(request.sid)

        print(f"玩家 {nickname} 加入房间 {room_id}，当前玩家: {room['players']}")

        # 通知房间内所有玩家
        emit('player_joined', {
            "code": 200,
            "nickname": nickname,
            "players": room['players']
        }, to=room_id)

    except Exception as e:
        print(f"加入房间错误: {str(e)}")
        emit('join_failed', {"code": 500, "msg": f"加入房间失败: {str(e)}"})

@socketio.on('init_game')
def handle_init_game(data):
    """初始化游戏（房主操作）"""
    try:
        room_id = data.get('room_id')
        print(f"初始化游戏请求: 房间号={room_id}")

        if room_id not in rooms:
            print(f"房间不存在: {room_id}")
            emit('game_init_failed', {"code": 404, "msg": "房间不存在"})
            return

        room = rooms[room_id]

        # 检查是否至少有一个人类玩家
        human_count = len(room['players'])
        print(f"房间 {room_id} 人类玩家数: {human_count}, 最大玩家数: {room['max_players']}")

        if human_count < 1:
            emit('game_init_failed', {"code": 400, "msg": "至少需要一名人类玩家"})
            return

        # 检查总玩家数是否至少为2
        if room['max_players'] < 2:
            emit('game_init_failed', {"code": 400, "msg": "总玩家数必须至少为2"})
            return

        # 计算AI数量
        ai_count = room['max_players'] - human_count
        print(f"需要添加的AI数量: {ai_count}")

        if ai_count < 0:
            emit('game_init_failed', {"code": 400, "msg": "人类玩家数超过最大玩家数"})
            return

        # 如果只有1名人类玩家，至少需要1个AI玩家
        if human_count == 1 and ai_count == 0:
            emit('game_init_failed', {"code": 400, "msg": "至少需要2名玩家（人类+AI）才能开始游戏"})
            return

        try:
            # 创建游戏实例
            print("正在创建游戏实例...")
            game = Game(room['max_players'], room['bb_amount'])

            # 替换游戏中的玩家（保留人类玩家，其余为AI）
            for i, player in enumerate(game.players):
                if i < human_count:
                    # 替换为联机人类玩家
                    human_info = room['players'][i]
                    player.name = human_info['name']
                    player.is_human = True
                else:
                    # AI玩家
                    ai_num = i - human_count + 1
                    player.name = f"AI-{ai_num}"
                    player.is_human = False

            # 记录所有玩家的名字以便调试
            player_names = [p.name for p in game.players]
            print(f"游戏玩家列表: {player_names}")

            room['game'] = game
            # 重置亮牌状态
            room['revealed_cards'] = {}

            print(f"游戏初始化成功! 房间号={room_id}, 总玩家数={room['max_players']}")

            # 广播游戏初始化状态给房间内所有玩家
            game_state = get_game_state_with_revealed_cards(room)
            print(f"广播游戏状态给房间 {room_id}")

            emit('game_inited', {
                "code": 200,
                "game_state": game_state,
                "human_count": human_count,
                "ai_count": ai_count
            }, to=room_id)

        except Exception as e:
            print(f"游戏初始化异常: {str(e)}")
            import traceback
            traceback.print_exc()
            emit('game_init_failed', {"code": 500, "msg": f"游戏初始化失败：{str(e)}"})

    except Exception as e:
        print(f"初始化游戏处理异常: {str(e)}")
        import traceback
        traceback.print_exc()
        emit('game_init_failed', {"code": 500, "msg": f"服务器错误：{str(e)}"})

@socketio.on('player_action')
def handle_player_action(data):
    """处理玩家操作（实时同步）"""
    try:
        room_id = data.get('room_id')
        action = data.get('action')
        amount = data.get('amount', 0)
        player_name = data.get('player_name')

        print(f"玩家操作: 房间={room_id}, 玩家={player_name}, 操作={action}, 金额={amount}")

        if room_id not in rooms:
            emit('action_failed', {"code": 404, "msg": "房间不存在"})
            return

        room = rooms[room_id]
        game = room.get('game')
        if not game or game.game_over:
            emit('action_failed', {"code": 400, "msg": "游戏未初始化或已结束"})
            return

        # 找到操作的玩家
        target_player = None
        for p in game.players:
            if p.name == player_name and p.is_human:
                target_player = p
                break
        if not target_player:
            emit('action_failed', {"code": 404, "msg": "玩家不存在或不是人类玩家"})
            return

        try:
            # 执行玩家操作
            game.player_action(is_human=True, action=action, amount=amount)
            # 广播最新状态给房间内所有玩家
            emit('action_success', {
                "code": 200,
                "game_state": get_game_state_with_revealed_cards(room)
            }, to=room_id)
        except Exception as e:
            print(f"玩家操作异常: {str(e)}")
            emit('action_failed', {"code": 500, "msg": f"操作失败：{str(e)}"})
    except Exception as e:
        print(f"处理玩家操作异常: {str(e)}")
        emit('action_failed', {"code": 500, "msg": f"服务器错误：{str(e)}"})

@socketio.on('next_round')
def handle_next_round(data):
    """进入下一回合（实时同步）"""
    try:
        room_id = data.get('room_id')
        if room_id not in rooms:
            emit('next_round_failed', {"code": 404, "msg": "房间不存在"})
            return

        room = rooms[room_id]
        game = room.get('game')
        if not game or game.game_over:
            emit('next_round_failed', {"code": 400, "msg": "游戏未初始化或已结束"})
            return

        try:
            game.next_round()
            # 广播最新状态
            emit('next_round_success', {
                "code": 200,
                "game_state": get_game_state_with_revealed_cards(room)
            }, to=room_id)
        except Exception as e:
            print(f"进入下一回合异常: {str(e)}")
            emit('next_round_failed', {"code": 500, "msg": f"进入下一回合失败：{str(e)}"})
    except Exception as e:
        print(f"处理下一回合异常: {str(e)}")
        emit('next_round_failed', {"code": 500, "msg": f"服务器错误：{str(e)}"})

# ==================== 亮牌相关事件 ====================
@socketio.on('reveal_card')
def handle_reveal_card(data):
    """亮出单张牌"""
    try:
        room_id = data.get('room_id')
        player_name = data.get('player_name')
        card_index = data.get('card_index', 0)  # 0或1，表示第一张或第二张

        print(f"亮牌请求: 房间={room_id}, 玩家={player_name}, 牌索引={card_index}")

        if room_id not in rooms:
            emit('action_failed', {"code": 404, "msg": "房间不存在"})
            return

        room = rooms[room_id]
        game = room.get('game')

        # 只能在游戏结束后亮牌
        if not game or not game.game_over:
            emit('card_revealed', {"code": 400, "msg": "游戏未结束，不能亮牌"})
            return

        # 初始化玩家的亮牌记录
        if player_name not in room['revealed_cards']:
            room['revealed_cards'][player_name] = []

        # 检查牌索引是否有效
        if card_index not in [0, 1]:
            emit('card_revealed', {"code": 400, "msg": "无效的牌索引"})
            return

        # 检查是否已经亮过这张牌
        if card_index in room['revealed_cards'][player_name]:
            emit('card_revealed', {"code": 400, "msg": "这张牌已经亮过了"})
            return

        # 添加亮牌记录
        room['revealed_cards'][player_name].append(card_index)

        # 广播亮牌事件给所有玩家
        emit('card_revealed', {
            "code": 200,
            "player_name": player_name,
            "card_index": card_index,
            "revealed_cards": room['revealed_cards']
        }, to=room_id)

        # 同时更新游戏状态
        emit('action_success', {
            "code": 200,
            "game_state": get_game_state_with_revealed_cards(room)
        }, to=room_id)
    except Exception as e:
        print(f"亮牌操作异常: {str(e)}")
        emit('card_revealed', {"code": 500, "msg": f"亮牌失败：{str(e)}"})

@socketio.on('reveal_all_cards')
def handle_reveal_all_cards(data):
    """亮出所有牌"""
    try:
        room_id = data.get('room_id')
        player_name = data.get('player_name')

        if room_id not in rooms:
            emit('action_failed', {"code": 404, "msg": "房间不存在"})
            return

        room = rooms[room_id]
        game = room.get('game')

        # 只能在游戏结束后亮牌
        if not game or not game.game_over:
            emit('card_revealed', {"code": 400, "msg": "游戏未结束，不能亮牌"})
            return

        # 设置玩家亮出所有牌
        room['revealed_cards'][player_name] = [0, 1]

        # 广播亮牌事件给所有玩家
        emit('card_revealed', {
            "code": 200,
            "player_name": player_name,
            "card_index": "all",
            "revealed_cards": room['revealed_cards']
        }, to=room_id)

        # 同时更新游戏状态
        emit('action_success', {
            "code": 200,
            "game_state": get_game_state_with_revealed_cards(room)
        }, to=room_id)
    except Exception as e:
        print(f"亮出所有牌异常: {str(e)}")
        emit('card_revealed', {"code": 500, "msg": f"操作失败：{str(e)}"})

@socketio.on('hide_all_cards')
def handle_hide_all_cards(data):
    """隐藏所有牌"""
    try:
        room_id = data.get('room_id')
        player_name = data.get('player_name')

        if room_id not in rooms:
            emit('action_failed', {"code": 404, "msg": "房间不存在"})
            return

        room = rooms[room_id]
        game = room.get('game')

        # 只能在游戏结束后操作
        if not game or not game.game_over:
            emit('card_revealed', {"code": 400, "msg": "游戏未结束，不能操作"})
            return

        # 隐藏玩家的所有牌
        if player_name in room['revealed_cards']:
            room['revealed_cards'][player_name] = []

        # 广播事件给所有玩家
        emit('card_revealed', {
            "code": 200,
            "player_name": player_name,
            "card_index": "none",
            "revealed_cards": room['revealed_cards']
        }, to=room_id)

        # 同时更新游戏状态
        emit('action_success', {
            "code": 200,
            "game_state": get_game_state_with_revealed_cards(room)
        }, to=room_id)
    except Exception as e:
        print(f"隐藏所有牌异常: {str(e)}")
        emit('card_revealed', {"code": 500, "msg": f"操作失败：{str(e)}"})

@socketio.on('reset_game')
def handle_reset_game(data):
    """重置游戏（房主操作）"""
    try:
        room_id = data.get('room_id')
        if room_id not in rooms:
            emit('reset_failed', {"code": 404, "msg": "房间不存在"})
            return

        room = rooms[room_id]
        if room.get('game'):
            room['game'].reset()
            room['game'] = None  # 清空游戏实例，允许重新初始化
            room['revealed_cards'] = {}  # 清空亮牌记录

        # 广播重置结果
        emit('reset_success', {"code": 200, "msg": "游戏已重置，可重新开始"}, to=room_id)
    except Exception as e:
        print(f"重置游戏异常: {str(e)}")
        emit('reset_failed', {"code": 500, "msg": f"重置失败：{str(e)}"})

@socketio.on('leave_room')
def handle_leave_room(data):
    """离开房间"""
    try:
        room_id = data.get('room_id')
        nickname = data.get('nickname')

        if room_id in rooms:
            room = rooms[room_id]
            # 移除玩家
            room['players'] = [p for p in room['players'] if p['name'] != nickname]
            # 移除玩家的亮牌记录
            if nickname in room['revealed_cards']:
                del room['revealed_cards'][nickname]
            # 移除socket记录
            if 'sockets' in room:
                room['sockets'].discard(request.sid)
            # 房主离开则销毁房间
            if nickname == room['host']:
                del rooms[room_id]
            else:
                # 通知其他玩家
                emit('player_left', {"nickname": nickname, "players": room['players']}, to=room_id)

        leave_room(room_id)
        emit('leave_success', {"code": 200, "msg": "已离开房间"})
    except Exception as e:
        print(f"离开房间异常: {str(e)}")
        emit('leave_success', {"code": 500, "msg": f"离开房间失败：{str(e)}"})

# ==================== 辅助函数 ====================
def get_game_state_with_revealed_cards(room):
    """获取包含亮牌状态的游戏状态"""
    if not room['game']:
        return None
    game_state = room['game'].get_game_state(hide_ai_hand=True)
    # 添加亮牌信息到游戏状态
    game_state['revealed_cards'] = room['revealed_cards']
    return game_state

# ==================== 辅助接口 ====================
@app.route('/api/get_local_ip')
def get_local_ip():
    """获取本机局域网IP（供前端显示）"""
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # 连接到公网IP（无需实际连接，仅用于获取本机IP）
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
    except Exception as e:
        print(f"获取本地IP错误: {str(e)}")
        local_ip = "127.0.0.1"
    finally:
        s.close()
    return jsonify({"code": 200, "local_ip": local_ip})

# ==================== 错误处理 ====================
@app.errorhandler(404)
def not_found(error):
    """处理404错误"""
    return jsonify({"code": 404, "msg": "请求的资源不存在"}), 404

@app.errorhandler(500)
def internal_error(error):
    """处理500错误"""
    return jsonify({"code": 500, "msg": "服务器内部错误"}), 500

# ==================== 主程序 ====================
if __name__ == '__main__':
    print("德州扑克服务器启动中...")
    print("访问地址: http://localhost:5000")
    print("局域网访问: http://你的IP地址:5000")

    # 创建必要的目录
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('js', exist_ok=True)

    # 启动SocketIO服务器
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)