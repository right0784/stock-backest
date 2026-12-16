import baostock as bs
import pandas as pd

# 1. 登录
lg = bs.login()
print(lg.error_code)
print(lg.error_msg)

# 2. 查询紫金矿业日线
rs = bs.query_history_k_data_plus(
    "sh.601899",
    "date,open,high,low,close,volume,amount,turn,pctChg",
    start_date="2023-01-01",
    end_date="2026-12-04",
    frequency="d",
    adjustflag="2"
)

# 3. 逐条读取，转成 DataFrame
data_list = []
while (rs.error_code == '0') & rs.next():
    data_list.append(rs.get_row_data())

df = pd.DataFrame(data_list, columns=rs.fields)

# 4. 数字列转数值
for col in ["open", "high", "low", "close", "volume", "amount", "turn", "pctChg"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 5. 查看并保存
print(df.head())
print("一共", len(df), "条")
df.to_csv("zijin.csv", index=False, encoding="utf-8-sig")

# 6. 退出
bs.logout()
# 计算20日均线
df['ma20'] = df['close'].rolling(20).mean()

# 顺势条件：20日均线向上，并且收盘价站在20日均线上方
df['shunshi'] = (df['ma20'] > df['ma20'].shift(1)) & (df['close'] > df['ma20'])

# 筛选出满足顺势条件的日期
print("===== 顺势信号 =====")
print(df[df['shunshi'] == True][['date','close','ma20']])
# 1. 近20日高点（shift(1)，不含今天，避免自己和自己对比）
df['近20日高'] = df['high'].rolling(20).max().shift(1)

# 2. 20日均量
df['20日均量'] = df['volume'].rolling(20).mean()

# 3. 放量条件：成交量大于20日均量的1.5倍
df['放量'] = df['volume'] > df['20日均量'] * 1.5

# 4. 买入条件：突破20日高点 + 放量 + 前面的顺势条件同时成立
df['买入'] = (df['close'] > df['近20日高']) & df['放量'] & df['shunshi']

# 打印触发这个买入信号的记录
print("===== 突破+放量+顺势 买入信号 =====")
print(df[df['买入'] == True][['date','close','近20日高','volume','20日均量']])


