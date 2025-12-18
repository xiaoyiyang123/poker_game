# poker_utils.py
import random
import itertools

# 基础配置
NUM_MAP = {1: 'A', 11: 'J', 12: 'Q', 13: 'K'}
REVERSE_NUM_MAP = {'A': 1, 'J': 11, 'Q': 12, 'K': 13}
COLORS = ['红桃', '方块', '黑桃', '梅花']
COLOR_STYLE_MAP = {
    '红桃': 'card-red',
    '方块': 'card-red',
    '黑桃': 'card-black',
    '梅花': 'card-black'
}
HAND_RANKS = {
    '同花顺': 9, '四条': 8, '葫芦': 7, '同花': 6, '顺子': 5,
    '三条': 4, '两对': 3, '一对': 2, '高牌': 1
}


def shuffle_card_pool():
    """生成并洗牌 52 张牌"""
    card_pool = []
    for num in range(1, 14):
        display_val = NUM_MAP.get(num, str(num))
        for color in COLORS:
            # 根据花色确定颜色类
            color_class = 'card-red' if color in ['红桃', '方块'] else 'card-black'
            card_pool.append({
                'num': num,
                'display_val': display_val,
                'color': color,
                'color_class': color_class  # 确保颜色类正确设置
            })
    random.shuffle(card_pool)
    return card_pool


def is_straight_func(nums):
    """判断是否为顺子"""
    # 处理A可以作为1或14的情况
    if 1 in nums:
        nums_with_ace_high = nums + [14]
    else:
        nums_with_ace_high = nums

    unique_nums = sorted(list(set(nums_with_ace_high)))
    if len(unique_nums) < 5:
        return False, 0

    # 检查普通顺子
    for i in range(len(unique_nums) - 4):
        seq = unique_nums[i:i + 5]
        if seq[-1] - seq[0] == 4:
            # 如果是A2345，返回5作为高点
            if seq == [1, 2, 3, 4, 5]:
                return True, 5
            return True, seq[-1]

    return False, 0


def get_hand_rank(cards):
    """计算最佳牌型，返回 (rank, secondary, name)"""
    all_combinations = list(itertools.combinations(cards, 5))
    best_rank = 0
    best_secondary = 0
    best_name = ""

    for combo in all_combinations:
        nums = [c['num'] for c in combo]
        colors = [c['color'] for c in combo]

        # 检查同花
        is_flush = len(set(colors)) == 1

        # 检查顺子
        is_straight, straight_high = is_straight_func(nums)

        # 统计数字频率
        num_count = {}
        for n in nums:
            num_count[n] = num_count.get(n, 0) + 1
        sorted_counts = sorted(num_count.items(), key=lambda x: (-x[1], -x[0]))
        counts = [c[1] for c in sorted_counts]
        values = [c[0] for c in sorted_counts]

        # 同花顺
        if is_straight and is_flush:
            rank = HAND_RANKS['同花顺']
            secondary = straight_high
            if rank > best_rank or (rank == best_rank and secondary > best_secondary):
                best_rank, best_secondary, best_name = rank, secondary, '同花顺'
        # 四条
        elif counts[0] == 4:
            rank = HAND_RANKS['四条']
            secondary = (values[0], values[1])
            if rank > best_rank or (rank == best_rank and secondary > best_secondary):
                best_rank, best_secondary, best_name = rank, secondary, '四条'
        # 葫芦
        elif counts[0] == 3 and counts[1] == 2:
            rank = HAND_RANKS['葫芦']
            secondary = (values[0], values[1])
            if rank > best_rank or (rank == best_rank and secondary > best_secondary):
                best_rank, best_secondary, best_name = rank, secondary, '葫芦'
        # 同花
        elif is_flush:
            rank = HAND_RANKS['同花']
            secondary = tuple(sorted(nums, reverse=True)[:5])
            if rank > best_rank or (rank == best_rank and secondary > best_secondary):
                best_rank, best_secondary, best_name = rank, secondary, '同花'
        # 顺子
        elif is_straight:
            rank = HAND_RANKS['顺子']
            secondary = straight_high
            if rank > best_rank or (rank == best_rank and secondary > best_secondary):
                best_rank, best_secondary, best_name = rank, secondary, '顺子'
        # 三条
        elif counts[0] == 3:
            rank = HAND_RANKS['三条']
            # 获取三条的值和最高的两个边牌
            three_of_a_kind = values[0]
            kickers = sorted([v for v in values if v != three_of_a_kind], reverse=True)[:2]
            secondary = (three_of_a_kind, kickers[0], kickers[1])
            if rank > best_rank or (rank == best_rank and secondary > best_secondary):
                best_rank, best_secondary, best_name = rank, secondary, '三条'
        # 两对
        elif counts[0] == 2 and counts[1] == 2:
            rank = HAND_RANKS['两对']
            # 获取两个对子的值和最高的边牌
            pairs = sorted([values[0], values[1]], reverse=True)
            kicker = [v for v in values[2:] if v not in pairs]
            kicker_value = kicker[0] if kicker else 0
            secondary = (pairs[0], pairs[1], kicker_value)
            if rank > best_rank or (rank == best_rank and secondary > best_secondary):
                best_rank, best_secondary, best_name = rank, secondary, '两对'
        # 一对
        elif counts[0] == 2:
            rank = HAND_RANKS['一对']
            # 获取对子的值和三个最高的边牌
            pair_value = values[0]
            kickers = sorted([v for v in values[1:] if v != pair_value], reverse=True)[:3]
            while len(kickers) < 3:
                kickers.append(0)
            secondary = (pair_value, kickers[0], kickers[1], kickers[2])
            if rank > best_rank or (rank == best_rank and secondary > best_secondary):
                best_rank, best_secondary, best_name = rank, secondary, '一对'
        # 高牌
        else:
            rank = HAND_RANKS['高牌']
            secondary = tuple(sorted(nums, reverse=True)[:5])
            if rank > best_rank or (rank == best_rank and secondary > best_secondary):
                best_rank, best_secondary, best_name = rank, secondary, '高牌'

    return best_rank, best_secondary, best_name


def count_outs(player_hand, community_cards):
    """计算出牌数（outs）：能提升牌型的牌数量"""
    all_cards = player_hand + community_cards

    # 简单实现：根据当前手牌强度估算outs
    if len(community_cards) == 0:
        # 翻牌前：根据手牌质量估算
        card1 = player_hand[0]
        card2 = player_hand[1]

        # 高牌outs
        if card1['num'] >= 10 or card2['num'] >= 10:
            outs = 6
        else:
            outs = 3
    elif len(community_cards) == 3:
        # 翻牌后：简单估算
        outs = random.randint(4, 9)
    elif len(community_cards) == 4:
        # 转牌后
        outs = random.randint(2, 6)
    else:
        # 河牌后
        outs = random.randint(0, 3)

    return min(outs, 15)


def calculate_win_rate(outs, current_round):
    """42法则计算胜率"""
    if current_round == 1:  # 翻牌前
        return min(outs * 2, 95)
    elif 1.1 <= current_round < 2.1:  # 翻牌后
        return min(outs * 4, 95)
    elif 2.1 <= current_round < 3.1:  # 转牌后
        return min(outs * 2, 95)
    else:  # 河牌后
        return 100 if outs > 0 else 0