import streamlit as st
import random

# --- Khai báo class Character ---
class Character:
    def __init__(self, name, team, hp=100000, mp=100000, str_=10000, int_=10000, mind=10000,
                 phy_def=5000, mag_def=5000, mind_def=5000, speed=1000, agility=1000):
        self.name = name
        self.team = team
        self.max_hp = hp
        self.hp = hp
        self.max_mp = mp
        self.mp = mp
        self.str_ = str_
        self.int_ = int_
        self.mind = mind
        self.phy_def = phy_def
        self.mag_def = mag_def
        self.mind_def = mind_def
        self.speed = speed
        self.agility = agility
        self.time_to_turn = 1 / speed

    def is_alive(self):
        return self.hp > 0

    def attack(self, target, type_):
        hit_chance = min(95, 50 + (self.agility - target.agility) * 0.05)
        if random.randint(1, 100) > hit_chance:
            return {'hit': False}

        crit_chance = min(30, self.agility * 0.01)
        is_crit = random.random() < crit_chance / 100

        if type_ == 'physical':
            atk = self.str_
            defense = target.phy_def
        elif type_ == 'magical':
            atk = self.int_
            defense = target.mag_def
        elif type_ == 'mind':
            atk = self.mind
            defense = target.mind_def
        else:
            atk = 0
            defense = 0

        base_damage = max(0, atk - defense + random.randint(-500, 500))
        if is_crit:
            base_damage = int(base_damage * 1.5)

        target.hp -= base_damage
        target.hp = max(0, target.hp)

        return {'hit': True, 'damage': base_damage, 'crit': is_crit, 'type': type_}

# --- Streamlit UI ---
st.title("⚔️ Turn-Based RPG (Speed Queue)")

# Khởi tạo game (lưu trong session_state)
if 'init' not in st.session_state:
    team1 = [
        Character("Hero1", "Team1", speed=1000),
        Character("Hero2", "Team1", speed=900)
    ]
    team2 = [
        Character("Demon1", "Team2", speed=500),
        Character("Demon2", "Team2", speed=800)
    ]
    st.session_state.team1 = team1
    st.session_state.team2 = team2
    st.session_state.all_chars = team1 + team2
    st.session_state.log = []
    st.session_state.turn = 1

# Hiển thị HP
st.subheader("📊 Status")
for c in st.session_state.all_chars:
    hp_bar = f"{c.hp}/{c.max_hp}" if c.is_alive() else "💀 Dead"
    st.write(f"**{c.name}** (Team: {c.team}) - HP: {hp_bar}")

# Nút next turn
if st.button("▶️ Next turn"):
    all_chars = st.session_state.all_chars

    # Tìm time_to_turn nhỏ nhất
    min_time = min(c.time_to_turn for c in all_chars if c.is_alive())

    # Giảm time_to_turn của tất cả
    for c in all_chars:
        if c.is_alive():
            c.time_to_turn -= min_time

    # Nhân vật sẵn sàng
    ready_chars = [c for c in all_chars if c.is_alive() and abs(c.time_to_turn) < 1e-8]
    actor = random.choice(ready_chars)

    # Chọn mục tiêu team địch
    targets = st.session_state.team2 if actor.team == "Team1" else st.session_state.team1
    alive_targets = [c for c in targets if c.is_alive()]
    if alive_targets:
        target = random.choice(alive_targets)
        type_ = random.choice(['physical', 'magical', 'mind'])
        result = actor.attack(target, type_)

        if not result['hit']:
            msg = f"{actor.name} tried to use {type_} attack on {target.name} but missed!"
        else:
            msg = f"{actor.name} used {type_} attack on {target.name} dealing {result['damage']} damage"
            if result['crit']:
                msg += " (CRIT!)"
        st.session_state.log.insert(0, msg)

    # Reset actor time_to_turn
    actor.time_to_turn += 1 / actor.speed
    st.session_state.turn += 1

# Nút restart
if st.button("🔄 Restart"):
    del st.session_state['init']

# In log
st.subheader("📜 Battle Log")
for entry in st.session_state.log[:10]:
    st.write(entry)

# Kết thúc
if not any(c.is_alive() for c in st.session_state.team1):
    st.error("💀 Team1 lost!")
elif not any(c.is_alive() for c in st.session_state.team2):
    st.success("🏆 Team1 won!")
