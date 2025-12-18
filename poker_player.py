"""玩家类模块：包含玩家属性和操作方法"""

class Player:
    """玩家类"""
    def __init__(self, name, is_human, hand, position):
        self.name = name
        self.is_human = is_human
        self.hand = hand  # 手牌
        self.position = position  # 位置：sb, bb, btn, mp等
        self.coins = 1000  # 初始金币
        self.bet_total = 0  # 总下注
        self.round_bet = 0  # 本轮下注
        self.is_folded = False  # 是否弃牌
        self.has_acted = False  # 本轮是否已行动
        self.best_hand_rank = None  # 最佳牌型
        self.players = []  # 其他玩家（AI决策时使用）
        self.strategy = None  # 策略实例

        # 为AI玩家初始化策略
        if not is_human:
            from poker_strategy import GTOStrategy
            self.strategy = GTOStrategy(self)

    """转换为字典用于序列化"""
    def to_dict(self, hide_ai_hand=True):
        """转换为字典用于序列化"""
        hand = self.hand if (self.is_human or not hide_ai_hand) else []
        return {
            'name': self.name,
            'is_human': self.is_human,
            'coins': self.coins,
            'bet_total': self.bet_total,
            'round_bet': self.round_bet,
            'hand': hand,
            'is_folded': self.is_folded,
            'best_hand_rank': self.best_hand_rank,
            'has_acted': self.has_acted,
            'position': self.position
        }

    """弃牌"""
    def fold(self):
        """弃牌"""
        self.is_folded = True
        self.round_bet = 0
        self.has_acted = True

    """过牌"""
    def check(self):
        """过牌"""
        self.has_acted = True

    """下注"""
    def bet(self, amount, bb_amount):
        """下注"""
        if amount < bb_amount:
            raise ValueError(f"下注金额不能小于1BB（{bb_amount}）")
        if amount > self.coins:
            raise ValueError("金币不足，无法下注")

        self.coins -= amount
        self.bet_total += amount
        self.round_bet = amount
        self.has_acted = True
        return amount

    """跟注"""
    def call(self, target_amount):
        """跟注"""
        if self.is_folded:
            raise ValueError("玩家已弃牌，无法跟注")
        need_amount = target_amount - self.round_bet
        if need_amount < 0:
            raise ValueError("当前下注已超过目标金额，无需跟注")
        if need_amount > self.coins:
            raise ValueError("金币不足，无法跟注")

        self.coins -= need_amount
        self.bet_total += need_amount
        self.round_bet += need_amount
        self.has_acted = True
        return need_amount

    """加注"""
    def raise_bet(self, amount, last_bet):
        """加注"""
        if amount <= last_bet:
            raise ValueError("加注金额必须大于当前下注")
        need_amount = amount - self.round_bet
        if need_amount > self.coins:
            raise ValueError("金币不足，无法加注")

        self.coins -= need_amount
        self.bet_total += need_amount
        self.round_bet = amount
        self.has_acted = True
        return need_amount

    """AI决策"""
    def ai_decision(self, community_cards, current_round, round_base_bet, is_bet_in_round, bb_amount):
        """AI决策"""
        if self.is_human or not self.strategy:
            raise ValueError("只有AI玩家可以使用AI决策")

        return self.strategy.make_decision(
            community_cards,
            current_round,
            round_base_bet,
            is_bet_in_round,
            bb_amount
        )

    """执行AI行动"""
    def execute_ai_action(self, action, amount, game):
        """执行AI行动"""
        try:
            if action == "fold":
                self.fold()
            elif action == "check":
                self.check()
            elif action == "bet":
                self.bet(amount, game.bb_amount)
                game.total_pot += amount
                game.last_bet_amount = amount
                game.is_bet_in_round = True
            elif action == "call":
                call_amount = self.call(game.last_bet_amount)
                game.total_pot += call_amount
            elif action == "raise":
                raise_amount = self.raise_bet(amount, game.last_bet_amount)
                game.total_pot += raise_amount
                game.last_bet_amount = amount
                game.is_bet_in_round = True
            else:
                return False
            return True
        except:
            return False