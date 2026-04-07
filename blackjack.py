import sys
import random
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QShortcut
from PyQt5.QtGui import QPixmap, QFont, QKeySequence
from PyQt5.QtCore import Qt

# Card class
class Card:
    def __init__(self, face, value, suit):
        self.face = face
        self.value = value
        self.suit = suit

# Blackjack GUI class
class BlackjackGame(QWidget):
    def __init__(self):
        super().__init__()
        # Persistent stats (survive across rounds)
        self.wins = 0
        self.losses = 0
        self.ties = 0
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Blackjack - PyQt5 GUI")
        self.setGeometry(200, 200, 600, 450)

        # Casino green background + button styling
        self.setStyleSheet("""
            QWidget { background-color: #0b6623; color: white; }
            QPushButton {
                background-color: #1a1a1a;
                color: white;
                border: 2px solid #f0c040;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #333; }
            QPushButton:disabled { background-color: #555; color: #999; border-color: #777; }
            QLabel { color: white; font-weight: bold; }
        """)

        # Layouts
        self.vbox = QVBoxLayout()
        self.dealer_box = QHBoxLayout()
        self.player_box = QHBoxLayout()
        self.controls = QHBoxLayout()

        # Labels for cards
        self.dealer_label = QLabel("Dealer's Cards:")
        self.player_label = QLabel("Player's Cards:")
        self.result_label = QLabel("Game in Progress")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.dealer_score_label = QLabel("Dealer Score: 0")
        self.player_score_label = QLabel("Player Score: 0")

        # Stats + deck count label
        self.stats_label = QLabel("Wins: 0   Losses: 0   Ties: 0   |   Cards left: 52")
        self.stats_label.setAlignment(Qt.AlignCenter)

        # Align dealer/player labels and scores
        self.dealer_layout = QHBoxLayout()
        self.dealer_layout.addWidget(self.dealer_label)
        self.dealer_layout.addStretch()
        self.dealer_layout.addWidget(self.dealer_score_label)

        self.player_layout = QHBoxLayout()
        self.player_layout.addWidget(self.player_label)
        self.player_layout.addStretch()
        self.player_layout.addWidget(self.player_score_label)

        # Buttons
        self.hit_btn = QPushButton("Hit (H)")
        self.stand_btn = QPushButton("Stand (S)")
        self.restart_btn = QPushButton("Restart (R)")

        self.hit_btn.clicked.connect(self.hit)
        self.stand_btn.clicked.connect(self.stand)
        self.restart_btn.clicked.connect(self.restart)

        # Keyboard shortcuts
        QShortcut(QKeySequence("H"), self, self.hit)
        QShortcut(QKeySequence("S"), self, self.stand)
        QShortcut(QKeySequence("R"), self, self.restart)

        # Add widgets to layouts
        self.vbox.addLayout(self.dealer_layout)
        self.vbox.addLayout(self.dealer_box)
        self.vbox.addLayout(self.player_layout)
        self.vbox.addLayout(self.player_box)
        self.vbox.addWidget(self.result_label)
        self.vbox.addWidget(self.stats_label)

        self.controls.addWidget(self.hit_btn)
        self.controls.addWidget(self.stand_btn)
        self.controls.addWidget(self.restart_btn)

        self.vbox.addLayout(self.controls)

        self.setLayout(self.vbox)
        self.restart()

    def init_deck(self):
        suits = ['♠', '♥', '♦', '♣']
        faces = {'A': 11, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '10': 10, 'J': 10, 'Q': 10, 'K': 10}
        deck = [Card(face, value, suit) for suit in suits for face, value in faces.items()]
        random.shuffle(deck)
        return deck

    def restart(self):
        # Reshuffle deck if running low (less than 10 cards)
        if not hasattr(self, 'deck') or len(self.deck) < 10:
            self.deck = self.init_deck()

        self.player_cards = []
        self.dealer_cards = []
        self.player_score = 0
        self.dealer_score = 0
        self.game_over = False
        self.round_counted = False  # Prevents double-counting a round in stats

        # Clear previous hands
        self.clear_layout(self.dealer_box)
        self.clear_layout(self.player_box)

        # Deal initial cards
        for _ in range(2):
            self.player_cards.append(self.deal_card())
            self.dealer_cards.append(self.deal_card())

        self.update_display()
        self.hit_btn.setDisabled(False)
        self.stand_btn.setDisabled(False)
        self.result_label.setText("Game in Progress")

    def deal_card(self):
        # Exception handling: if deck is somehow empty, reshuffle a new one
        try:
            return self.deck.pop()
        except IndexError:
            print("Deck was empty — reshuffling a new deck.")
            self.deck = self.init_deck()
            return self.deck.pop()

    def calculate_score(self, cards):
        score = sum(card.value for card in cards)
        aces = sum(1 for card in cards if card.face == 'A')
        while score > 21 and aces:
            score -= 10
            aces -= 1
        return score

    def update_display(self):
        self.clear_layout(self.dealer_box)
        self.clear_layout(self.player_box)

        for i, card in enumerate(self.dealer_cards):
            color = "red" if card.suit in ['♥', '♦'] else "black"
            if i == 0 and not self.game_over:
                color = "blue"
                label_text = "🂠"
            else:
                label_text = f"{card.face}{card.suit}"

            label = QLabel(label_text)
            label.setFont(QFont("Arial", 16, QFont.Bold))
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet(f"border: 2px solid black; padding: 10px; background: white; color: {color}; min-width: 60px; min-height: 100px;")
            self.dealer_box.addWidget(label)

        for card in self.player_cards:
            color = "red" if card.suit in ['♥', '♦'] else "black"
            label = QLabel(f"{card.face}{card.suit}")
            label.setFont(QFont("Arial", 16, QFont.Bold))
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet(f"border: 2px solid black; padding: 10px; background: white; color: {color}; min-width: 60px; min-height: 100px;")
            self.player_box.addWidget(label)

        self.player_score = self.calculate_score(self.player_cards)
        self.dealer_score = self.calculate_score(self.dealer_cards)

        self.player_score_label.setText(f"Player Score: {self.player_score}")
        self.dealer_score_label.setText(f"Dealer Score: {self.dealer_score if self.game_over else '?'}")

        # Update stats + cards left
        self.stats_label.setText(
            f"Wins: {self.wins}   Losses: {self.losses}   Ties: {self.ties}   |   Cards left: {len(self.deck)}"
        )

        if self.player_score > 21:
            self.result_label.setText("Player Busts! Dealer Wins!")
            self.hit_btn.setDisabled(True)
            self.stand_btn.setDisabled(True)
            self.game_over = True
            if not self.round_counted:
                self.losses += 1
                self.round_counted = True
            self.stats_label.setText(
                f"Wins: {self.wins}   Losses: {self.losses}   Ties: {self.ties}   |   Cards left: {len(self.deck)}"
            )

    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def hit(self):
        if not self.game_over:
            self.player_cards.append(self.deal_card())
            self.player_score = self.calculate_score(self.player_cards)
            self.update_display()

            if self.player_score > 21:
                self.result_label.setText("Player Busts! Dealer Wins!")
                self.hit_btn.setDisabled(True)
                self.stand_btn.setDisabled(True)
                self.game_over = True
                self.update_display()

    def stand(self):
        if self.game_over:
            return

        self.hit_btn.setDisabled(True)
        self.stand_btn.setDisabled(True)

        while self.dealer_score < 17:
            self.dealer_cards.append(self.deal_card())
            self.dealer_score = self.calculate_score(self.dealer_cards)

        self.game_over = True
        self.update_display()

        # Determine result + update stats
        if self.dealer_score > 21:
            self.result_label.setText("Dealer Busts! Player Wins!")
            if not self.round_counted:
                self.wins += 1
                self.round_counted = True
        elif self.dealer_score > self.player_score:
            self.result_label.setText("Dealer Wins!")
            if not self.round_counted:
                self.losses += 1
                self.round_counted = True
        elif self.dealer_score < self.player_score:
            self.result_label.setText("Player Wins!")
            if not self.round_counted:
                self.wins += 1
                self.round_counted = True
        else:
            self.result_label.setText("It's a Tie!")
            if not self.round_counted:
                self.ties += 1
                self.round_counted = True

        # Refresh stats label with final count
        self.stats_label.setText(
            f"Wins: {self.wins}   Losses: {self.losses}   Ties: {self.ties}   |   Cards left: {len(self.deck)}"
        )
        QApplication.processEvents()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    game = BlackjackGame()
    game.show()
    sys.exit(app.exec_())
