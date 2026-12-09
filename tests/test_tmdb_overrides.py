import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from unittest.mock import patch

from scripts.weekly_check import (
    find_tmdb_override,
    load_tmdb_overrides,
    tmdb_title_override,
    write_json,
)


class TmdbOverrideTests(unittest.TestCase):
    def test_finds_override_by_atmovies_id_first(self):
        overrides = {
            "movie-id": {"tmdb_id": 1, "source_titles": ["同名片"]},
            "title:other": {"tmdb_id": 2, "source_titles": ["同名片"]},
        }

        override = find_tmdb_override(
            {"atmovies_id": "movie-id", "title_zh": "同名片"}, overrides
        )

        self.assertEqual(override["tmdb_id"], 1)

    def test_finds_override_by_confirmed_source_title(self):
        overrides = {
            "title:銀河寫手": {
                "tmdb_id": 1196840,
                "source_titles": ["銀河寫手", "Galaxy Writer"],
            }
        }

        override = find_tmdb_override(
            {"atmovies_id": "new-id", "title_en": "Galaxy Writer"}, overrides
        )

        self.assertEqual(override["tmdb_id"], 1196840)

    def test_tomorrow_concert_uses_confirmed_atmovies_override(self):
        overrides = {
            "ftko99799079": {
                "tmdb_id": 1741921,
                "title_zh": "TOMORROW X TOGETHER VR CONCERT : ENDLESS RIDE",
            }
        }

        override = find_tmdb_override(
            {"atmovies_id": "ftko99799079", "title_zh": "TOMORROW"}, overrides
        )

        self.assertEqual(override["tmdb_id"], 1741921)

    def test_love_not_comedy_uses_confirmed_atmovies_override(self):
        overrides = {
            "fjjp43653895": {
                "tmdb_id": 1701409,
                "title_zh": "LOVE ≠ COMEDY",
            }
        }

        override = find_tmdb_override(
            {"atmovies_id": "fjjp43653895", "title_zh": "LOVE ≠ COMEDY"},
            overrides,
        )

        self.assertEqual(override["tmdb_id"], 1701409)

    @patch("scripts.weekly_check.load_tmdb_overrides")
    def test_uses_persistent_title_override(self, load_overrides):
        load_overrides.return_value = {
            "title:泥面人": {"tmdb_id": 1400940, "title_zh": "泥面人"}
        }

        self.assertEqual(tmdb_title_override(1400940), "泥面人")

    def test_json_writer_preserves_source_wording_without_opencc_conversion(self):
        with TemporaryDirectory() as directory:
            output_path = Path(directory) / "output.json"
            write_json(output_path, {"synopsis": "猛烈攻擊干擾", "title": "泥面人"})
            written = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(written["synopsis"], "猛烈攻擊干擾")
        self.assertEqual(written["title"], "泥面人")

    def test_user_confirmed_matches_are_persistent(self):
        overrides = load_tmdb_overrides()
        expected = {
            "粽邪4": 1433568,
            "劇場版 境界的彼方 -I'LL BE HERE- 未來篇": 333622,
            "極限攀登1": 1280454,
            "藝妓日記": 489552,
            "書店裡的影像詩：生活不在他方": 1678745,
            "幕末太陽傳": 125217,
            "雁之寺": 333361,
            "Look Back(2024)": 1244492,
            "驀然回首(2024)": 1244492,
            "驀然回首（真人版）": 1591675,
            "白色情迷 經典數位修復": 109,
            "紅色情深 經典數位修復": 110,
            "攻殼機動隊1995": 9323,
            "人吶，為什麼要跑步？": 1758564,
            "Fall 2": 1101412,
            "Fall 2: Deadpoint": 1101412,
            "墜2": 1101412,
            "喵咪總動員": 1425552,
            "喵迷總動員": 1425552,
            "Die werckmeistersche Werckmeister harmoniak": 23160,
            "Werckmeister harmóniák": 23160,
            "鯨魚馬戲團": 23160,
            "哈姆雷特—Hiran Abeysekera版": 1507580,
            "Hamlet (2026)": 1507580,
            "National Theatre Live: Hamlet": 1507580,
            "「黑蜥蜴」「Diamond IMPULSE（鑽石衝動）」 “Black Lizard” “Diamond IMPULSE”": 1758522,
            "Diamond IMPULSE（鑽石衝動）": 1758522,
            "Diamond IMPULSE": 1758522,
            "洲崎樂園 赤信號": 125222,
            "安詳之獸": 125253,
            "高年級實習生": 607833,
            "Perfume“Cold Sleep” Perfume“Cold Sleep”-25 years Document-": 1603232,
            "Perfume“Cold Sleep Perfume“Cold Sleep”-25 years Document-": 1603232,
            "Perfume \"Cold Sleep\" -25 years Document-": 1603232,
            "ENHYPEN VR CONCERT : DESTINY": 1769154,
            "One Piece : Baron Omatsuri and the secret Island": 44729,
            "花神咖啡館": 85033,
            "成人童話": 1174128,
            "LOVE LIVE! 蓮之空女學院學園偶像俱樂部": 1675042,
            "猛鬼大學4": 1610936,
            "SB19 Wakas at Simula SB19 Wakas at Simula: The Trilogy Concert Finale In Cinemas": 1776482,
            "SB19 Wakas at Simula: The Trilogy Concert Finale": 1776482,
            "One Piece IV Movie: Adventure of Dead End": 44727,
            "航海王4": 44727,
            "驚天劫機 Hijacked": 1479953,
            "驚天劫機": 1479953,
            "一個人旅行": 1339646,
            "名偵探柯南 第30號殺人事件": 1777750,
            "大搜查線N.E.W.": 1491083,
            "大搜查線 N.E.W.": 1491083,
            "航海王喬巴身世之謎": 44731,
            "鬼降靈": 1575667,
            "Lầu Chú Hỏa": 1575667,
            "進擊的鼓手 4K重映": 244786,
            "Look Back": 1244492,
            "復仇者聯盟：終局之戰加碼重映_特別場3": 299534,
            "AVENGERS: ENDGAME ENCORE_SPECAIL3": 299534,
            "音樂劇《刀劍亂舞》〜月夜一縷〜": 1744239,
            "音樂劇《刀劍亂舞》〜月夜一縷〜現場直播 Live Viewing Touken Ranbu：The Musical ”Tsukiyoichiru”": 1744239,
            "歐威爾：2+2=5": 1098534,
            "鋼之鍊金術師劇場版 Fullmetal Alchemist: the sacred stars of milos": 80518,
            "獨奏者之舞": 1695300,
            "鬼入室": 1558497,
            "YORUSHIKA LIVE 「盜作」": 1740268,
            "駭速劫案": 938150,
            "魔法科高中的劣等生 四葉繼承篇": 1310387,
            "The Irregular at Magic High School THE MOVIE": 1310387,
            "滯留": 1425859,
            "Remain": 1425859,
            "天羅地網": 615121,
            "The Thomas Crown Affair": 615121,
            "比如父子": 605320,
            "門當父不對之親家駕到": 1400336,
            "Focker-in-Law": 1400336,
            "樂園的孩子": 1584855,
            "黑潮": 1630206,
            "晚窒息": 1433055,
            "劇場版 「BanG Dream! Ave Mujica prima aurora」": 1614539,
            "活命水特弓隊": 1148558,
            "六個說謊的大學生": 1545057,
            "麥可傑克森：流行樂之王": 1139252,
            "加速世界 INFINITE BURST": 381873,
            "進擊的鼓手  4K重映_特別場2": 244786,
            "WHIPLASH_SPECIAL2": 244786,
            "同級生：10週年重映": 372754,
            "窗外有藍天 經典數位修復": 11257,
            "讓子彈飛 全新4K修復版": 51533,
            "鋼之鍊金術師劇場版": 80518,
            "TOMORROW X TOGETHER WORLD TOUR ACT TOMORROW": 1688795,
            "TOMORROW X TOGETHER WORLD TOUR ACT TOMOR TOMORROW X TOGETHER WORLD TOUR ACT TOMORROW": 1688795,
            "追蹤者遊戲W 水魚交融": 1663504,
            "樂園追放": 304023,
            "樂園追放 心之共鳴": 1236857,
            "樂園追放：心之共鳴": 1236857,
            "Everybody Digs Bill Evans": 1378791,
            "Hen": 1382513,
            "雞智逃亡生活": 1382513,
            "正義女聲": 1706689,
            "First Voice": 1706689,
            "大天使": 1562642,
            "Archangel": 1562642,
            "Ghost Soldier": 1562642,
            "皎潔深宵之月": 1410955,
            "Uruwashi no Yoi no Tsuki": 1410955,
            "暴雪": 1244809,
            "你和我的房間這種感覺": 1600745,
            "你和我的房間 這種感覺": 1600745,
            "鬼的花嫁": 1592586,
            "南國再見，南國": 88811,
            "南國再見南國": 88811,
            "Goodbye South, Goodbye": 88811,
            "迴山": 1785807,
            "即使媽媽已經不在了": 1675182,
            "無處安放我的雙眼": 1728590,
            "Nowhere to Lay My Eyes": 1728590,
            "夜鶯": 458896,
            "The Nightingale": 458896,
            "暗影天使": 1651263,
            "不可思議庭園與兩人祕密": 1663937,
            "不可思議庭園與兩人秘密": 1663937,
            "情慾下的自尊：慟哭": 1591402,
            "情慾下的自尊：終戀": 1591609,
            "嘻哈糶手": 1609611,
            "嘻哈糶⼿": 1609611,
            "（QA場）晚窒息": 1433055,
        }
        for title, tmdb_id in expected.items():
            with self.subTest(title=title):
                override = find_tmdb_override({"title_zh": title}, overrides)
                self.assertIsNotNone(override)
                self.assertEqual(override["tmdb_id"], tmdb_id)


if __name__ == "__main__":
    unittest.main()
