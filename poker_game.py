"""德州扑克游戏核心逻辑"""
import random
import itertools
from collections import Counter


# 花色
class Suit:
    """花色"""
    HEARTS = "红桃"
    DIAMONDS = "方块"
    CLUBS = "梅花"
    SPADES = "黑桃"


class Rank:
    """牌面值"""

    def __init__(self, value, display):
        self.value = value
        self.display = display

    def __eq__(self, other):
        return self.value == other.value

    def __lt__(self, other):
        return self.value < other.value

    def __repr__(self):
        return self.display


# 定义所有牌面值
TWO = Rank(2, "2")
THREE = Rank(3, "3")
FOUR = Rank(4, "4")
FIVE = Rank(5, "5")
SIX = Rank(6, "6")
SEVEN = Rank(7, "7")
EIGHT = Rank(8, "8")
NINE = Rank(9, "9")
TEN = Rank(10, "10")
JACK = Rank(11, "J")
QUEEN = Rank(12, "Q")
KING = Rank(13, "K")
ACE = Rank(14, "A")

ALL_RANKS = [TWO, THREE, FOUR, FIVE, SIX, SEVEN, EIGHT, NINE, TEN, JACK, QUEEN, KING, ACE]


class Card:
    """扑克牌"""

    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.color = "红桃" if suit in [Suit.HEARTS, Suit.DIAMONDS] else "黑桃"
        self.color_class = "red" if suit in [Suit.HEARTS, Suit.DIAMONDS] else "black"
        self.display_val = rank.display
        self.value = rank.value

    def __repr__(self):
        return f"{self.suit}{self.rank.display}"

    def __eq__(self, other):
        return self.value == other.value and self.suit == other.suit

    def __lt__(self, other):
        return self.value < other.value


class HandRank:
    """手牌等级"""
    HIGH_CARD = 1  # 高牌
    ONE_PAIR = 2  # 一对
    TWO_PAIR = 3  # 两对
    THREE_OF_A_KIND = 4  # 三条
    STRAIGHT = 5  # 顺子
    FLUSH = 6  # 同花
    FULL_HOUSE = 7  # 葫芦
    FOUR_OF_A_KIND = 8  # 四条
    STRAIGHT_FLUSH = 9  # 同花顺
    ROYAL_FLUSH = 10  # 皇家同花顺


class HandEvaluator:
    """手牌评估器"""

    @staticmethod
    def evaluate_hand(cards):
        """评估手牌（7张牌中选5张最好的组合）"""
        if len(cards) < 5:
            return HandRank.HIGH_CARD, []

        # 生成所有5张牌的组合
        best_rank = HandRank.HIGH_CARD
        best_cards = []

        for combo in itertools.combinations(cards, 5):
            rank, hand_cards = HandEvaluator._evaluate_five_card_hand(list(combo))
            if rank > best_rank:
                best_rank = rank
                best_cards = hand_cards
            elif rank == best_rank:
                # 如果等级相同，比较具体牌的大小
                if HandEvaluator._compare_hands(hand_cards, best_cards) > 0:
                    best_cards = hand_cards

        return best_rank, best_cards

    @staticmethod
    def _evaluate_five_card_hand(cards):
        """评估5张牌的手牌"""
        # 按牌面值排序
        cards.sort(reverse=True)
        values = [card.value for card in cards]
        suits = [card.suit for card in cards]

        # 检查是否是同花
        is_flush = len(set(suits)) == 1

        # 检查是否是顺子
        is_straight = HandEvaluator._is_straight(values)

        # 检查牌面值的分布
        value_counts = Counter(values)
        count_values = list(value_counts.values())

        # 皇家同花顺
        if is_flush and is_straight and values[0] == 14 and values[4] == 10:
            return HandRank.ROYAL_FLUSH, cards

        # 同花顺
        if is_flush and is_straight:
            return HandRank.STRAIGHT_FLUSH, cards

        # 四条
        if 4 in count_values:
            return HandRank.FOUR_OF_A_KIND, HandEvaluator._arrange_cards_by_pattern(cards, 4, 1)

        # 葫芦
        if 3 in count_values and 2 in count_values:
            return HandRank.FULL_HOUSE, HandEvaluator._arrange_cards_by_pattern(cards, 3, 2)

        # 同花
        if is_flush:
            return HandRank.FLUSH, cards

        # 顺子
        if is_straight:
            return HandRank.STRAIGHT, cards

        # 三条
        if 3 in count_values:
            return HandRank.THREE_OF_A_KIND, HandEvaluator._arrange_cards_by_pattern(cards, 3, 1, 1)

        # 两对
        if count_values.count(2) == 2:
            return HandRank.TWO_PAIR, HandEvaluator._arrange_cards_by_pattern(cards, 2, 2, 1)

        # 一对
        if 2 in count_values:
            return HandRank.ONE_PAIR, HandEvaluator._arrange_cards_by_pattern(cards, 2, 1, 1, 1)

        # 高牌
        return HandRank.HIGH_CARD, cards

    @staticmethod
    def _is_straight(values):
        """检查是否是顺子"""
        # 处理A可以作为1的特殊情况
        unique_values = sorted(set(values), reverse=True)

        if len(unique_values) < 5:
            return False

        # 检查普通顺子
        for i in range(len(unique_values) - 4):
            if unique_values[i] - unique_values[i + 4] == 4:
                return True

        # 检查A-2-3-4-5顺子
        if set([14, 2, 3, 4, 5]).issubset(set(values)):
            return True

        return False

    @staticmethod
    def _arrange_cards_by_pattern(cards, *patterns):
        """按照指定模式排列牌（例如4-1, 3-2, 3-1-1等）"""
        cards = cards.copy()
        result = []
        value_counts = Counter(card.value for card in cards)

        for pattern in patterns:
            # 找到符合当前模式的牌面值
            for value, count in sorted(value_counts.items(), key=lambda x: (-x[1], -x[0])):
                if count >= pattern:
                    # 添加相应数量的牌
                    added = 0
                    remaining_cards = []
                    for card in cards:
                        if card.value == value and added < pattern:
                            result.append(card)
                            added += 1
                        else:
                            remaining_cards.append(card)
                    cards = remaining_cards
                    # 从计数中移除已使用的牌
                    value_counts[value] -= pattern
                    if value_counts[value] == 0:
                        del value_counts[value]
                    break

        # 添加剩余的牌
        result.extend(sorted(cards, reverse=True))
        return result

    @staticmethod
    def _compare_hands(hand1, hand2):
        """比较两手牌，返回1表示hand1更好，-1表示hand2更好，0表示平局"""
        for card1, card2 in zip(hand1, hand2):
            if card1.value > card2.value:
                return 1
            elif card1.value < card2.value:
                return -1
        return 0

    @staticmethod
    def get_hand_name(rank):
        """获取手牌等级的名称"""
        names = {
            HandRank.HIGH_CARD: "高牌",
            HandRank.ONE_PAIR: "一对",
            HandRank.TWO_PAIR: "两对",
            HandRank.THREE_OF_A_KIND: "三条",
            HandRank.STRAIGHT: "顺子",
            HandRank.FLUSH: "同花",
            HandRank.FULL_HOUSE: "葫芦",
            HandRank.FOUR_OF_A_KIND: "四条",
            HandRank.STRAIGHT_FLUSH: "同花顺",
            HandRank.ROYAL_FLUSH: "皇家同花顺"
        }
        return names.get(rank, "未知")


class Player:
    """玩家"""

    def __init__(self, name, is_human=True):
        self.name = name
        self.is_human = is_human
        self.coins = 1000  # 初始金币
        self.hand = []  # 手牌
        self.is_folded = False  # 是否弃牌
        self.round_bet = 0  # 本轮下注
        self.bet_total = 0  # 总下注
        self.has_acted = False  # 本轮是否已行动
        self.best_hand_rank = None  # 最佳手牌等级
        self.best_hand_cards = []  # 最佳手牌组合

    def __repr__(self):
        return f"Player({self.name}, 金币:{self.coins}, 手牌:{self.hand})"


class Game:
    """游戏主类"""

    def __init__(self, player_count=4, bb_amount=10):
        # 验证玩家数量
        if player_count < 2 or player_count > 9:
            raise ValueError("玩家数量必须在2-9之间")

        self.player_count = player_count
        self.bb_amount = bb_amount  # 大盲注金额
        self.sb_amount = bb_amount // 2  # 小盲注金额

        print(f"创建游戏: 玩家数={player_count}, BB={bb_amount}")

        # 初始化玩家
        self.players = [Player(f"玩家{i + 1}", is_human=False) for i in range(player_count)]

        # 游戏状态
        self.deck = []
        self.community_cards = []
        self.pot = 0
        self.current_player = 0
        self.round = 1  # 1:翻牌前, 1.1:翻牌后, 2:转牌前, 2.1:转牌后, 3:河牌前, 3.1:河牌后
        self.small_blind_pos = 0
        self.big_blind_pos = 1
        self.last_bet = bb_amount
        self.min_raise = bb_amount
        self.game_over = False
        self.winner = None

        # 初始化牌组并开始游戏
        self.reset_deck()
        self.deal_cards()
        self.post_blinds()

        print(f"游戏初始化完成: 玩家={[p.name for p in self.players]}, 底池={self.pot}")

    def reset_deck(self):
        """重置牌组"""
        self.deck = []
        suits = [Suit.HEARTS, Suit.DIAMONDS, Suit.CLUBS, Suit.SPADES]
        for suit in suits:
            for rank in ALL_RANKS:
                self.deck.append(Card(suit, rank))
        random.shuffle(self.deck)
        print(f"重置牌组，剩余{len(self.deck)}张牌")

    def deal_cards(self):
        """发牌"""
        # 每个玩家发2张牌
        for player in self.players:
            if len(self.deck) >= 2:
                player.hand = [self.deck.pop(), self.deck.pop()]
                print(f"给玩家 {player.name} 发牌: {player.hand}")

    def post_blinds(self):
        """下盲注"""
        # 小盲注
        sb_player = self.players[self.small_blind_pos]
        sb_bet = min(self.sb_amount, sb_player.coins)
        sb_player.coins -= sb_bet
        sb_player.round_bet = sb_bet
        sb_player.bet_total = sb_bet
        self.pot += sb_bet

        # 大盲注
        bb_player = self.players[self.big_blind_pos]
        bb_bet = min(self.bb_amount, bb_player.coins)
        bb_player.coins -= bb_bet
        bb_player.round_bet = bb_bet
        bb_player.bet_total = bb_bet
        self.pot += bb_bet

        # 设置当前下注
        self.last_bet = bb_bet
        self.min_raise = bb_bet

        print(f"小盲注: {sb_player.name} 下注 {sb_bet}")
        print(f"大盲注: {bb_player.name} 下注 {bb_bet}")
        print(f"当前底池: {self.pot}")

        # 设置当前玩家为大盲注后的第一个玩家
        self.current_player = (self.big_blind_pos + 1) % self.player_count
        # 跳过已弃牌的玩家
        while self.players[self.current_player].is_folded and self.current_player != self.big_blind_pos:
            self.current_player = (self.current_player + 1) % self.player_count

        print(f"当前行动玩家: {self.players[self.current_player].name}")

    def player_action(self, is_human=True, action="check", amount=0):
        """玩家行动"""
        player = self.players[self.current_player]

        print(f"玩家 {player.name} 执行操作: {action}, 金额: {amount}")

        if player.is_folded:
            raise ValueError("已弃牌的玩家不能行动")

        if player.coins <= 0:
            raise ValueError("玩家金币不足")

        # 根据行动处理
        if action == "fold":
            player.is_folded = True
            player.has_acted = True
            print(f"玩家 {player.name} 弃牌")

        elif action == "check":
            if player.round_bet < self.last_bet:
                raise ValueError("有未跟注的金额，不能过牌")
            player.has_acted = True
            print(f"玩家 {player.name} 过牌")

        elif action == "call":
            call_amount = self.last_bet - player.round_bet
            if call_amount > player.coins:
                call_amount = player.coins
            player.coins -= call_amount
            player.round_bet += call_amount
            player.bet_total += call_amount
            self.pot += call_amount
            player.has_acted = True
            print(f"玩家 {player.name} 跟注 {call_amount}, 剩余金币: {player.coins}")

        elif action == "bet":
            if amount < self.bb_amount:
                raise ValueError(f"下注金额不能小于大盲注({self.bb_amount})")
            if amount > player.coins:
                amount = player.coins
            player.coins -= amount
            player.round_bet = amount
            player.bet_total += amount
            self.pot += amount
            self.last_bet = amount
            self.min_raise = amount
            player.has_acted = True
            print(f"玩家 {player.name} 下注 {amount}, 剩余金币: {player.coins}")

        elif action == "raise":
            if amount <= self.last_bet:
                raise ValueError(f"加注金额必须大于当前下注({self.last_bet})")
            if amount - player.round_bet > player.coins:
                amount = player.coins + player.round_bet
            actual_raise = amount - player.round_bet
            player.coins -= actual_raise
            player.round_bet = amount
            player.bet_total += actual_raise
            self.pot += actual_raise
            self.last_bet = amount
            self.min_raise = amount - self.last_bet
            player.has_acted = True
            print(f"玩家 {player.name} 加注到 {amount}, 剩余金币: {player.coins}")

        # AI自动行动（如果玩家不是人类）
        if not player.is_human and not self.game_over:
            self.ai_action(player)
        else:
            # 人类玩家行动后，移动到下一个玩家
            self.move_to_next_player()

        # 检查是否所有玩家都行动完毕
        if self.check_round_complete():
            self.next_round()

    def ai_action(self, player):
        """AI玩家行动"""
        if player.is_folded or player.coins <= 0:
            return

        print(f"AI玩家 {player.name} 开始行动")

        # 简单的AI策略
        if self.last_bet > player.round_bet:
            # 需要跟注或加注
            if random.random() < 0.3:  # 30%概率弃牌
                player.is_folded = True
                print(f"AI {player.name} 弃牌")
            elif random.random() < 0.5:  # 50%概率跟注
                call_amount = min(self.last_bet - player.round_bet, player.coins)
                player.coins -= call_amount
                player.round_bet += call_amount
                player.bet_total += call_amount
                self.pot += call_amount
                print(f"AI {player.name} 跟注 {call_amount}")
            else:  # 20%概率加注
                raise_amount = self.last_bet + random.randint(self.bb_amount, self.bb_amount * 2)
                raise_amount = min(raise_amount, player.coins + player.round_bet)
                actual_raise = raise_amount - player.round_bet
                player.coins -= actual_raise
                player.round_bet = raise_amount
                player.bet_total += actual_raise
                self.pot += actual_raise
                self.last_bet = raise_amount
                self.min_raise = raise_amount - self.last_bet
                print(f"AI {player.name} 加注到 {raise_amount}")
        else:
            # 可以过牌或下注
            if random.random() < 0.4:  # 40%概率下注
                bet_amount = random.randint(self.bb_amount, self.bb_amount * 2)
                bet_amount = min(bet_amount, player.coins)
                player.coins -= bet_amount
                player.round_bet = bet_amount
                player.bet_total += bet_amount
                self.pot += bet_amount
                self.last_bet = bet_amount
                self.min_raise = bet_amount
                print(f"AI {player.name} 下注 {bet_amount}")
            else:
                print(f"AI {player.name} 过牌")

        player.has_acted = True
        self.move_to_next_player()

        # 检查是否所有玩家都行动完毕
        if self.check_round_complete():
            self.next_round()

    def move_to_next_player(self):
        """移动到下一个未弃牌的玩家"""
        original = self.current_player
        while True:
            self.current_player = (self.current_player + 1) % self.player_count
            player = self.players[self.current_player]

            # 如果回到原点，说明所有玩家都行动完毕
            if self.current_player == original:
                break

            # 如果玩家未弃牌且还有金币，选择该玩家
            if not player.is_folded and player.coins > 0:
                print(f"切换到玩家 {player.name}")
                break

    def check_round_complete(self):
        """检查当前回合是否完成"""
        # 获取所有未弃牌的玩家
        active_players = [p for p in self.players if not p.is_folded and p.coins > 0]

        if len(active_players) <= 1:
            print("只剩一个活跃玩家，回合完成")
            return True

        # 检查所有未弃牌玩家是否都行动了
        all_acted = all(p.has_acted for p in active_players)

        # 检查所有未弃牌玩家的下注是否相等
        if all_acted:
            bets = [p.round_bet for p in active_players]
            all_bets_equal = all(b == bets[0] for b in bets)
            if all_bets_equal:
                print("所有玩家已行动且下注相等，回合完成")
            return all_bets_equal

        return False

    def next_round(self):
        """进入下一回合"""
        print(f"进入下一回合，当前回合: {self.round}")

        # 重置玩家行动状态
        for player in self.players:
            player.has_acted = False
            player.round_bet = 0

        # 更新回合
        if self.round == 1:  # 翻牌前 -> 翻牌后
            self.round = 1.1
            # 发3张公共牌
            for _ in range(3):
                if self.deck:
                    card = self.deck.pop()
                    self.community_cards.append(card)
                    print(f"发出公共牌: {card}")

        elif self.round == 1.1:  # 翻牌后 -> 转牌前
            self.round = 2
            print("进入转牌前下注轮")

        elif self.round == 2:  # 转牌前 -> 转牌后
            self.round = 2.1
            # 发第4张公共牌（转牌）
            if self.deck:
                card = self.deck.pop()
                self.community_cards.append(card)
                print(f"发出转牌: {card}")

        elif self.round == 2.1:  # 转牌后 -> 河牌前
            self.round = 3
            print("进入河牌前下注轮")

        elif self.round == 3:  # 河牌前 -> 河牌后
            self.round = 3.1
            # 发第5张公共牌（河牌）
            if self.deck:
                card = self.deck.pop()
                self.community_cards.append(card)
                print(f"发出河牌: {card}")

        elif self.round == 3.1:  # 河牌后 -> 游戏结束
            print("所有回合完成，确定赢家")
            self.determine_winner()
            return

        # 重置下注
        self.last_bet = 0
        self.min_raise = self.bb_amount

        # 设置当前玩家为小盲注后的第一个未弃牌玩家
        self.current_player = (self.small_blind_pos + 1) % self.player_count
        while self.players[self.current_player].is_folded:
            self.current_player = (self.current_player + 1) % self.player_count

        print(f"下一回合开始，当前行动玩家: {self.players[self.current_player].name}")

        # 如果有AI玩家，让AI自动行动
        current_player = self.players[self.current_player]
        if not current_player.is_human and not self.game_over:
            print(f"AI玩家 {current_player.name} 自动行动")
            self.ai_action(current_player)

    def determine_winner(self):
        """确定赢家（使用完整的牌型比较）"""
        print("开始确定赢家...")

        # 获取未弃牌的玩家
        active_players = [p for p in self.players if not p.is_folded]
        print(f"未弃牌玩家: {[p.name for p in active_players]}")

        if len(active_players) == 1:
            # 只有一个玩家未弃牌，直接获胜
            self.winner = active_players[0]
            self.winner.best_hand_rank = HandRank.HIGH_CARD
            print(f"只有一个玩家未弃牌，赢家: {self.winner.name}")
        elif len(active_players) > 1:
            # 为每个玩家计算最佳手牌
            for player in active_players:
                # 合并手牌和公共牌
                all_cards = player.hand + self.community_cards
                rank, best_cards = HandEvaluator.evaluate_hand(all_cards)
                player.best_hand_rank = rank
                player.best_hand_cards = best_cards
                print(f"玩家 {player.name} 手牌: {player.hand}, 最佳牌型: {HandEvaluator.get_hand_name(rank)}")

            # 找出最佳手牌
            best_players = []
            best_rank = HandRank.HIGH_CARD

            for player in active_players:
                if player.best_hand_rank > best_rank:
                    best_rank = player.best_hand_rank
                    best_players = [player]
                elif player.best_hand_rank == best_rank:
                    # 相同等级，需要比较具体牌的大小
                    if not best_players:
                        best_players.append(player)
                    else:
                        # 比较当前玩家和已有最佳玩家的手牌
                        comparison = HandEvaluator._compare_hands(
                            player.best_hand_cards,
                            best_players[0].best_hand_cards
                        )
                        if comparison > 0:
                            best_players = [player]
                        elif comparison == 0:
                            best_players.append(player)

            # 选择赢家（如果有多个平局，随机选择一个）
            if len(best_players) == 1:
                self.winner = best_players[0]
                print(f"赢家: {self.winner.name}, 牌型: {HandEvaluator.get_hand_name(self.winner.best_hand_rank)}")
            else:
                # 多个玩家平局，平分底池（这里简化处理，随机选一个）
                self.winner = random.choice(best_players)
                print(f"平局，随机选择赢家: {self.winner.name}")
        else:
            # 所有玩家都弃牌，没有赢家
            self.winner = None
            print("所有玩家都弃牌，没有赢家")

        # 赢家获得底池
        if self.winner:
            self.winner.coins += self.pot
            print(f"赢家 {self.winner.name} 获得底池 {self.pot}，现在有 {self.winner.coins} 金币")

        self.game_over = True
        print("游戏结束")

    def get_game_state(self, hide_ai_hand=True):
        """获取游戏状态"""
        players_state = []
        for i, player in enumerate(self.players):
            player_state = {
                "name": player.name,
                "coins": player.coins,
                "is_human": player.is_human,
                "is_folded": player.is_folded,
                "round_bet": player.round_bet,
                "bet_total": player.bet_total,
                "has_acted": player.has_acted,
                "hand": [],
                "best_hand_rank": HandEvaluator.get_hand_name(player.best_hand_rank) if player.best_hand_rank else None
            }

            # 添加手牌信息（AI手牌可能隐藏）
            for card in player.hand:
                if player.is_human or not hide_ai_hand or self.game_over:
                    card_info = {
                        "color": card.color,
                        "color_class": card.color_class,
                        "display_val": card.display_val,
                        "value": card.value,
                        "suit": card.suit
                    }
                else:
                    # 隐藏AI手牌
                    card_info = {
                        "color": "背面",
                        "color_class": "black",
                        "display_val": "?",
                        "value": 0,
                        "suit": ""
                    }
                player_state["hand"].append(card_info)

            players_state.append(player_state)

        community_state = []
        for card in self.community_cards:
            card_info = {
                "color": card.color,
                "color_class": card.color_class,
                "display_val": card.display_val,
                "value": card.value,
                "suit": card.suit
            }
            community_state.append(card_info)

        winner_state = None
        if self.winner:
            winner_state = {
                "name": self.winner.name,
                "coins": self.winner.coins,
                "best_hand_rank": HandEvaluator.get_hand_name(
                    self.winner.best_hand_rank) if self.winner.best_hand_rank else "高牌"
            }

        return {
            "players": players_state,
            "community_cards": community_state,
            "current_round": self.round,
            "total_pot": self.pot,
            "current_actor_pos": self.current_player,
            "small_blind_pos": self.small_blind_pos,
            "big_blind_pos": self.big_blind_pos,
            "last_bet_amount": self.last_bet,
            "is_bet_in_round": self.last_bet > 0,
            "bb_amount": self.bb_amount,
            "game_over": self.game_over,
            "winner": winner_state
        }

    def reset(self):
        """重置游戏"""
        self.__init__(self.player_count, self.bb_amount)


# 测试代码
if __name__ == "__main__":
    print("测试德州扑克游戏...")

    # 创建一个4人游戏测试
    try:
        game = Game(4, 10)
        print("游戏创建成功!")

        # 显示游戏状态
        state = game.get_game_state()
        print(f"底池: {state['total_pot']}")
        print(f"当前行动玩家位置: {state['current_actor_pos']}")
        print(f"玩家状态:")
        for i, player in enumerate(state['players']):
            print(f"  {i}. {player['name']}: 金币{player['coins']}, 手牌{len(player['hand'])}张")

        # 测试玩家操作
        print("\n测试玩家操作...")
        current_player = game.players[state['current_actor_pos']]
        print(f"当前玩家: {current_player.name}")

        if current_player.is_human:
            print("执行跟注操作...")
            game.player_action(is_human=True, action="call", amount=10)

    except Exception as e:
        print(f"测试失败: {str(e)}")
        import traceback

        traceback.print_exc()