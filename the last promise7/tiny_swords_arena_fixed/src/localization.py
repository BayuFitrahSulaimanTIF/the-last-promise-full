from __future__ import annotations

LANGUAGE_ORDER = ["id", "en", "ja", "zh", "de"]
LANGUAGE_NAMES = {
    "id": "Indonesia",
    "en": "English",
    "ja": "日本語",
    "zh": "中文",
    "de": "Deutsch",
}

TRANSLATIONS = {
    "id": {
        "start": "Mulai",
        "menu_enter_start": "ENTER / SPACE untuk mulai",
        "menu_move": "WASD / Arrow: bergerak",
        "menu_attack": "SPACE: serang musuh",
        "menu_collect": "Ambil gold dan wood untuk menambah score",
        "menu_goal": "Tujuan: bertahan selama mungkin dan kalahkan wave musuh",
        "settings_title": "PENGATURAN",
        "language": "Bahasa",
        "game_volume": "Suara Game",
        "music": "Musik",
        "sound_effects": "Efek Suara",
        "save": "Simpan",
        "saved": "Pengaturan tersimpan",
        "close": "Tutup",
        "pause": "JEDA",
        "pause_hint1": "Tekan P atau klik tombol pause",
        "pause_hint2": "untuk melanjutkan permainan",
        "game_over": "GAME OVER",
        "score": "Score",
        "wave": "Wave",
        "game_over_hint": "Tekan R untuk restart atau ESC untuk menu",
        "hud_hint": "WASD / Arrow bergerak • SPACE serang • Shift sprint • P / tombol atas = pause",
        "wave_announce": "Wave {wave}!",
    },
    "en": {
        "start": "Start",
        "menu_enter_start": "Press ENTER / SPACE to start",
        "menu_move": "WASD / Arrow: move",
        "menu_attack": "SPACE: attack enemies",
        "menu_collect": "Collect gold and wood to increase your score",
        "menu_goal": "Goal: survive as long as possible and defeat enemy waves",
        "settings_title": "SETTINGS",
        "language": "Language",
        "game_volume": "Game Volume",
        "music": "Music",
        "sound_effects": "Sound Effects",
        "save": "Save",
        "saved": "Settings saved",
        "close": "Close",
        "pause": "PAUSE",
        "pause_hint1": "Press P or click the pause button",
        "pause_hint2": "to resume the game",
        "game_over": "GAME OVER",
        "score": "Score",
        "wave": "Wave",
        "game_over_hint": "Press R to restart or ESC for menu",
        "hud_hint": "WASD / Arrow move • SPACE attack • Shift sprint • P / top button = pause",
        "wave_announce": "Wave {wave}!",
    },
    "ja": {
        "start": "スタート",
        "menu_enter_start": "ENTER / SPACE で開始",
        "menu_move": "WASD / Arrow: 移動",
        "menu_attack": "SPACE: 攻撃",
        "menu_collect": "ゴールドと木材を集めてスコアを増やす",
        "menu_goal": "目標: できるだけ長く生き残り、敵のウェーブを倒す",
        "settings_title": "設定",
        "language": "言語",
        "game_volume": "ゲーム音量",
        "music": "音楽",
        "sound_effects": "効果音",
        "save": "保存",
        "saved": "設定を保存しました",
        "close": "閉じる",
        "pause": "一時停止",
        "pause_hint1": "Pキーまたは上の一時停止ボタンを押して",
        "pause_hint2": "ゲームを再開します",
        "game_over": "ゲームオーバー",
        "score": "スコア",
        "wave": "ウェーブ",
        "game_over_hint": "Rで再開、ESCでメニューへ",
        "hud_hint": "WASD / Arrow 移動 • SPACE 攻撃 • Shift ダッシュ • P / 上ボタン = 一時停止",
        "wave_announce": "ウェーブ {wave}!",
    },
    "zh": {
        "start": "开始",
        "menu_enter_start": "按 ENTER / SPACE 开始",
        "menu_move": "WASD / Arrow: 移动",
        "menu_attack": "SPACE: 攻击",
        "menu_collect": "收集金币和木材来提高分数",
        "menu_goal": "目标: 尽可能长时间生存并击败敌人波次",
        "settings_title": "设置",
        "language": "语言",
        "game_volume": "游戏音量",
        "music": "音乐",
        "sound_effects": "音效",
        "save": "保存",
        "saved": "设置已保存",
        "close": "关闭",
        "pause": "暂停",
        "pause_hint1": "按 P 或点击暂停按钮",
        "pause_hint2": "即可继续游戏",
        "game_over": "游戏结束",
        "score": "分数",
        "wave": "波次",
        "game_over_hint": "按 R 重新开始，按 ESC 返回菜单",
        "hud_hint": "WASD / Arrow 移动 • SPACE 攻击 • Shift 冲刺 • P / 顶部按钮 = 暂停",
        "wave_announce": "第 {wave} 波!",
    },
    "de": {
        "start": "Starten",
        "menu_enter_start": "ENTER / SPACE zum Starten",
        "menu_move": "WASD / Pfeile: bewegen",
        "menu_attack": "SPACE: angreifen",
        "menu_collect": "Sammle Gold und Holz, um deine Punkte zu erhöhen",
        "menu_goal": "Ziel: so lange wie möglich überleben und Gegnerwellen besiegen",
        "settings_title": "EINSTELLUNGEN",
        "language": "Sprache",
        "game_volume": "Spiel-Lautstärke",
        "music": "Musik",
        "sound_effects": "Soundeffekte",
        "save": "Speichern",
        "saved": "Einstellungen gespeichert",
        "close": "Schließen",
        "pause": "PAUSE",
        "pause_hint1": "Drücke P oder klicke auf die Pause-Taste",
        "pause_hint2": "um das Spiel fortzusetzen",
        "game_over": "SPIEL VORBEI",
        "score": "Punkte",
        "wave": "Welle",
        "game_over_hint": "Drücke R zum Neustart oder ESC für das Menü",
        "hud_hint": "WASD / Pfeile bewegen • SPACE Angriff • Shift Sprint • P / obere Taste = Pause",
        "wave_announce": "Welle {wave}!",
    },
}


class Localizer:
    def __init__(self, language: str = "id") -> None:
        self.language = language if language in LANGUAGE_ORDER else "id"

    def set_language(self, language: str) -> None:
        if language in LANGUAGE_ORDER:
            self.language = language

    def text(self, key: str, **kwargs) -> str:
        value = TRANSLATIONS.get(self.language, TRANSLATIONS["id"]).get(key)
        if value is None:
            value = TRANSLATIONS["en"].get(key, key)
        return value.format(**kwargs) if kwargs else value

    def language_name(self, code: str | None = None) -> str:
        return LANGUAGE_NAMES.get(code or self.language, code or self.language)
