# テストの点数リスト
scores = [95, 78, 85, 60, 91, 82]

# scores リストから点数を一つずつ取り出して、
# score という名前で処理を繰り返します
# インデント（字下げ）された部分が繰り返し実行されます
for score in scores:
    # score の値によって、評価を決めます
    if score >= 90:
        grade = "優"
    elif score >= 80:
        grade = "良"
    else:
        grade = "可"

    # 処理している点数と、決まった評価を表示します
    print(f"点数: {score}, 評価: {grade}")
