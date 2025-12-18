"""游戏状态管理模块：处理状态序列化与验证"""

class GameStateManager:
    """游戏状态管理类"""
    @staticmethod
    def get_player_state(player, hide_ai_hand=True):
        """获取玩家状态字典"""
        hand = player.hand if (player.is_human or not hide_ai_hand) else []
        return {
            'name': player.name,
            'is_human': player.is_human,
            'coins': player.coins,
            'bet_total': player.bet_total,
            'round_bet': player.round_bet,
            'hand': hand,
            'is_folded': player.is_folded,
            'best_hand_rank': player.best_hand_rank,
            'has_acted': player.has_acted,
            'position': player.position
        }

    @staticmethod
    def validate_game_state(state):
        """验证游戏状态合法性"""
        required_fields = [
            'game_id', 'players', 'total_pot', 'community_cards',
            'current_round', 'game_over', 'bb_amount'
        ]
        for field in required_fields:
            if field not in state:
                raise ValueError(f"游戏状态缺少必要字段: {field}")
        return True

    @staticmethod
    def get_round_display(round_num):
        """转换回合数为显示文本"""
        round_map = {
            1: "翻牌前",
            1.1: "翻牌后",
            2: "转牌前",
            2.1: "转牌后",
            3: "河牌前",
            3.1: "河牌后"
        }
        return round_map.get(round_num, f"回合 {round_num}")