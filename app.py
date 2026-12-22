import streamlit as st
import matplotlib.pyplot as plt

# ページ設定（スマホで見やすいレイアウト）
st.set_page_config(page_title="大学生の幸福度ポートフォリオ診断", layout="centered")

# 日本語フォント設定（クラウド環境・Windows・Mac対応）
plt.rcParams['font.sans-serif'] = ['IPAPGothic', 'Hiragino Sans', 'Yu Gothic', 'Meiryo', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

st.title("大学生のポートフォリオ診断")
st.caption("あなたの「将来（自由・基盤）」と「現在（体験・豊かさ）」のバランスを可視化します。")

# --- 1. 月収と目標比率の設定 ---
st.subheader("① あなたの基本設定")
income = st.number_input("自由に使える月収（バイト代・仕送り等）[円]", min_value=10000, max_value=1000000, value=80000, step=5000)

target_future_pct = st.slider("理想とする「将来」に使う割合（残りが「現在」）[％]", min_value=0, max_value=100, value=50, step=5)
target_present_pct = 100 - target_future_pct
st.info(f" あなたの目標バランス：**将来 {target_future_pct}% ： 現在 {target_present_pct}%**")

# --- 2. 支出の内訳スライダー ---
st.subheader("② 毎月の使い道（スライダーで調整）")

col1, col2 = st.columns(2)
with col1:
    st.markdown("**🔵 【将来】基盤・自己投資**")
    fixed = st.slider("生活必需費・通信費", 0, int(income), min(25000, int(income)), step=1000)
    skill = st.slider("書籍・資格・スキルアップ", 0, int(income), min(10000, int(income)), step=1000)
    future_other = st.slider("その他（予備費・将来の準備等）", 0, int(income), min(5000, int(income)), step=1000)

with col2:
    st.markdown("**🟠 【現在】経験・心の豊かさ**")
    hobby = st.slider("趣味（推し活・ライブ・旅行等）", 0, int(income), min(15000, int(income)), step=1000)
    dining = st.slider("交際費（友人との食事・カフェ等）", 0, int(income), min(15000, int(income)), step=1000)
    present_other = st.slider("その他（日用品・サブスク・雑費等）", 0, int(income), min(5000, int(income)), step=1000)

# 計算処理
total_spent = fixed + skill + future_other + hobby + dining + present_other
surplus = income - total_spent

# スライダー連動の合計金額表示バー
st.markdown("---")
s1, s2 = st.columns(2)
s1.metric("💸 毎月の支出合計", f"¥{total_spent:,}", f"月収 ¥{income:,} のうち")
if surplus >= 0:
    s2.metric("💰 残りの貯蓄・投資枠（将来）", f"¥{surplus:,}", "自動で将来枠に加算されます")
else:
    s2.metric("⚠️ 予算オーバー（赤字）", f"-¥{abs(surplus):,}", "支出を減らしてください", delta_color="inverse")

st.divider()

# --- 3. 診断結果とグラフ描画 ---
if surplus < 0:
    st.error(f"⚠️ **予算オーバーです！（赤字額：¥{abs(surplus):,}）**\n\n上のスライダーを下げて支出を調整するか、月収を見直してください。")
else:
    # 将来枠 = 生活基盤 + 自己投資 + その他（将来） + 将来への貯蓄・投資（余剰）
    future_total = fixed + skill + future_other + surplus
    # 現在枠 = 趣味 + 交際費 + その他（現在）
    present_total = hobby + dining + present_other

    actual_future_pct = round((future_total / income) * 100, 1)
    actual_present_pct = round((present_total / income) * 100, 1)

    st.subheader("③ あなたのポートフォリオ診断結果")
    
    # メトリクス表示
    m1, m2, m3 = st.columns(3)
    m1.metric("将来枠の合計（貯蓄・基盤）", f"¥{future_total:,}", f"全体の {actual_future_pct}%")
    m2.metric("現在枠の合計（体験・日常）", f"¥{present_total:,}", f"全体の {actual_present_pct}%")
    diff = round(actual_future_pct - target_future_pct, 1)
    m3.metric("目標とのギャップ", f"{diff:+.1f}%", "将来寄り" if diff > 0 else ("現在寄り" if diff < 0 else "目標ピッタリ！"))

    # グラフ描画
    fig, ax = plt.subplots(figsize=(7, 5.2), dpi=300)
    labels = [
        f'【将来】生活必需・通信費\n¥{fixed:,}',
        f'【将来】書籍・資格・スキル\n¥{skill:,}',
        f'【将来】その他・予備費\n¥{future_other:,}',
        f'【将来】貯蓄・投資\n¥{surplus:,}',
        f'【現在】趣味（推し活・旅行等）\n¥{hobby:,}',
        f'【現在】交際費\n¥{dining:,}',
        f'【現在】その他・雑費\n¥{present_other:,}'
    ]
    sizes = [fixed, skill, future_other, surplus, hobby, dining, present_other]
    colors = ['#64b5f6', '#2196f3', '#1565c0', '#0d47a1', '#ffa726', '#f57c00', '#d84315']

    # 0円の項目を除外
    filtered = [(l, s, c) for l, s, c in zip(labels, sizes, colors) if s > 0]
    f_labels, f_sizes, f_colors = zip(*filtered)

    # 4.5%未満の極小スライスは枠からはみ出るため文字を非表示にする
    def format_pct(pct):
        return f'{pct:.0f}%' if pct >= 4.5 else ''

    wedges, texts, autotexts = ax.pie(
        f_sizes,
        labels=f_labels,
        autopct=format_pct,
        pctdistance=0.77,
        labeldistance=1.12,
        startangle=90,
        counterclock=False,
        colors=f_colors,
        wedgeprops={'width': 0.46, 'edgecolor': 'white', 'linewidth': 2.5},
        textprops={'fontsize': 9.5, 'fontweight': 'bold', 'color': '#222222'}
    )

    # グラフ内の％数字を太字・白抜き・大きめサイズに修正
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(11)
        autotext.set_fontweight('bold')

    # 中央の比率テキスト
    ax.text(0, 0, f'将来 {actual_future_pct:.0f}%\n:\n現在 {actual_present_pct:.0f}%',
            ha='center', va='center', fontsize=13, fontweight='bold', color='#222222')
    
    plt.tight_layout()
    st.pyplot(fig)
