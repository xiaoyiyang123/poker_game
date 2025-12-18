"""扑克策略模块：包含GTO策略、手牌评估等功能"""

def calculate_hand_rank(cards):
    """计算手牌排名"""
    if len(cards) < 5:
        return (0, [], "不足5张牌")

    # 提取数值和花色
    values = sorted([c['num'] for c in cards], reverse=True)
    suits = [c['color'] for c in cards]

    # 检查同花顺
    is_flush = len(set(suits)) == 1
    is_straight = False
    unique_values = sorted(list(set(values)), reverse=True)

    if len(unique_values) == 5:
        if unique_values[0] - unique_values[-1] == 4:
            is_straight = True
        # 特殊情况：A-2-3-4-5
        elif unique_values == [14, 5, 4, 3, 2]:
            is_straight = True
            unique_values = [5, 4, 3, 2, 1]  # 降低A-2-3-4-5的优先级

    if is_flush and is_straight:
        if unique_values[0] == 14:  # A最大的同花顺
            return (9, unique_values, "皇家同花顺")
        return (8, unique_values, "同花顺")

    # 检查四条
    value_counts = {}
    for v in values:
        value_counts[v] = value_counts.get(v, 0) + 1
    counts = sorted(value_counts.values(), reverse=True)

    if counts[0] == 4:
        four_value = [k for k, v in value_counts.items() if v == 4][0]
        kicker = [k for k, v in value_counts.items() if v == 1][0]
        return (7, [four_value, kicker], "四条")

    # 检查葫芦
    if counts[0] == 3 and counts[1] == 2:
        three_value = [k for k, v in value_counts.items() if v == 3][0]
        pair_value = [k for k, v in value_counts.items() if v == 2][0]
        return (6, [three_value, pair_value], "葫芦")

    # 检查同花
    if is_flush:
        return (5, unique_values, "同花")

    # 检查顺子
    if is_straight:
        return (4, unique_values, "顺子")

    # 检查三条
    if counts[0] == 3:
        three_value = [k for k, v in value_counts.items() if v == 3][0]
        kickers = sorted([k for k, v in value_counts.items() if v == 1], reverse=True)[:2]
        return (3, [three_value] + kickers, "三条")

    # 检查两对
    if counts[0] == 2 and counts[1] == 2:
        pairs = sorted([k for k, v in value_counts.items() if v == 2], reverse=True)
        kicker = [k for k, v in value_counts.items() if v == 1][0]
        return (2, pairs + [kicker], "两对")

    # 检查一对
    if counts[0] == 2:
        pair_value = [k for k, v in value_counts.items() if v == 2][0]
        kickers = sorted([k for k, v in value_counts.items() if v == 1], reverse=True)[:3]
        return (1, [pair_value] + kickers, "一对")

    # 高牌
    return (0, unique_values[:5], "高牌")

def count_outs(hand, community_cards):
    """计算 outs（改进牌的数量）"""
    all_cards = hand + community_cards
    used_values = {c['num'] for c in all_cards}
    used_suits = {c['color'] for c in all_cards}

    # 简单outs计算（实际游戏中需要更复杂的逻辑）
    outs = 0

    # 计算同花outs
    suit_counts = {}
    for c in all_cards:
        suit_counts[c['color']] = suit_counts.get(c['color'], 0) + 1
    max_suit = max(suit_counts.values())
    if max_suit >= 4:
        outs += 9  # 同花听牌通常有9张outs

    # 计算顺子outs
    values = sorted([c['num'] for c in all_cards])
    unique_values = sorted(list(set(values)))
    if len(unique_values) >= 3:
        gaps = 0
        for i in range(1, len(unique_values)):
            gaps += unique_values[i] - unique_values[i-1] - 1
        if gaps <= 2:
            outs += 8  # 顺子听牌通常有8张outs

    return outs

"""公共牌结构调整因子"""
def _board_texture_adjustment(community_cards):
    """公共牌结构调整因子"""
    if len(community_cards) < 3:
        return 1.0

    nums = [c['num'] for c in community_cards]
    colors = [c['color'] for c in community_cards]

    # 同花可能性
    color_count = {}
    for color in colors:
        color_count[color] = color_count.get(color, 0) + 1
    max_color = max(color_count.values())

    # 顺子可能性
    sorted_nums = sorted(nums)
    is_connected = any(sorted_nums[i + 1] - sorted_nums[i] <= 2
                       for i in range(len(sorted_nums) - 1))

    adjustment = 1.0
    if max_color >= 3:
        adjustment *= 0.9
    if is_connected:
        adjustment *= 0.9
    return adjustment

"""所罗门修正的胜率计算"""
def _solomon_win_rate(outs, stage):
    """所罗门修正的胜率计算"""
    if stage in [1, 1.1]:  # 翻牌前/后
        return outs * 4
    elif stage in [2, 2.1]:  # 转牌前/后
        return outs * 2
    return outs * 2  # 河牌阶段

class GTOStrategy:
    """GTO策略类"""
    def __init__(self, player):
        self.player = player

    """位置调整因子（GTO原则：位置越好，范围越宽）"""
    def _get_position_factor(self):
        """位置调整因子（GTO原则：位置越好，范围越宽）"""
        adjustments = {
            'btn': 1.3,  # 按钮位最有利
            'mp': 1.1,  # 中位
            'bb': 0.9,  # 大盲
            'sb': 0.8  # 小盲
        }
        return adjustments.get(self.player.position, 1.0)

    """计算底池赔率"""
    def calculate_pot_odds(self, call_amount, total_pot):
        """计算底池赔率"""
        if call_amount == 0:
            return float('inf')
        return total_pot / call_amount

    """生成AI决策"""
    def make_decision(self, community_cards, current_round,
                      round_base_bet, is_bet_in_round, bb_amount):
        """生成AI决策"""
        # 计算核心参数
        from poker_game import Player
        hand_strength = self._calculate_hand_strength(community_cards, current_round)
        win_rate = hand_strength * 100
        pos_factor = self._get_position_factor()
        adjusted_win_rate = win_rate * pos_factor

        # 底池信息
        total_pot = sum(p.round_bet for p in self.player.players) if hasattr(self.player, 'players') else 0
        call_amount = round_base_bet - self.player.round_bet if is_bet_in_round else 0
        pot_odds = self.calculate_pot_odds(call_amount, total_pot + call_amount)

        # 决策分支
        if is_bet_in_round:
            return self._facing_bet_decision(call_amount, adjusted_win_rate,
                                             pot_odds, round_base_bet, bb_amount)
        else:
            return self._first_action_decision(adjusted_win_rate, total_pot, bb_amount)

    """翻后手牌强度评估（使用42法则）"""
    def _calculate_hand_strength(self, community_cards, stage):
        """翻后手牌强度评估（使用42法则）"""
        if len(community_cards) == 0:
            return self._preflop_hand_strength()

        # 计算outs
        outs = count_outs(self.player.hand, community_cards)

        # 使用42法则计算胜率（所罗门修正）
        win_rate = _solomon_win_rate(outs, stage)

        # 根据公共牌结构调整
        board_adjustment = _board_texture_adjustment(community_cards)

        # 综合胜率
        final_win_rate = win_rate * board_adjustment

        return final_win_rate / 100.0  # 转换为0-1范围

    """翻前手牌强度评估"""
    def _preflop_hand_strength(self):
        """翻前手牌强度评估"""
        # 简化版：基于手牌组合评估强度
        card1, card2 = self.player.hand
        val1, val2 = card1['num'], card2['num']
        is_suited = card1['color'] == card2['color']

        # 对子
        if val1 == val2:
            if val1 >= 11:  # J以上对子
                return 0.8
            elif val1 >= 8:  # 8-10对子
                return 0.65
            else:  # 小对子
                return 0.5

        # 非对子
        high = max(val1, val2)
        low = min(val1, val2)

        # 高张差距
        gap = high - low

        if high >= 14:  # A
            if low >= 10:  # A10+
                return 0.75 if is_suited else 0.65
            elif low >= 8:  # A8-A9
                return 0.6 if is_suited else 0.5
            else:  # A2-A7
                return 0.5 if is_suited else 0.4

        if high >= 13:  # K
            if low >= 10:  # K10+
                return 0.65 if is_suited else 0.55
            else:  # K2-K9
                return 0.5 if is_suited else 0.4

        # 中等牌
        return 0.4 if is_suited and gap <= 2 else 0.3

    """面对下注时的决策"""
    def _facing_bet_decision(self, call_amount, win_rate, pot_odds, current_bet, bb_amount):
        """面对下注时的决策"""
        # 胜率高于底池赔率时跟注
        required_win_rate = 1 / (pot_odds + 1) * 100

        if win_rate > required_win_rate + 10:  # 胜率明显高于所需
            # 强牌加注
            raise_amount = current_bet * 2 if current_bet > 0 else bb_amount * 3
            return ("raise", raise_amount)
        elif win_rate > required_win_rate:  # 胜率略高于所需
            return ("call", call_amount)
        else:  # 胜率不足
            return ("fold", 0)

    """首先行动时的决策"""
    def _first_action_decision(self, win_rate, total_pot, bb_amount):
        """首先行动时的决策"""
        if win_rate > 60:  # 强牌
            bet_amount = max(bb_amount * 3, total_pot // 2)
            return ("bet", bet_amount)
        elif win_rate > 40:  # 中等强度牌
            # 50%概率下注，50%概率过牌（GTO混合策略）
            import random
            if random.random() < 0.5:
                bet_amount = max(bb_amount * 2, total_pot // 3)
                return ("bet", bet_amount)
            else:
                return ("check", 0)
        else:  # 弱牌
            return ("check", 0)