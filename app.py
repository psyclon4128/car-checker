from flask import Flask, render_template, request, redirect, flash
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = 'secret'
DATA_PATH = './data/car_data.xlsx'

# 최초 파일이 없으면 빈 데이터프레임 생성
if not os.path.exists(DATA_PATH):
    df = pd.DataFrame(columns=['이름', '소속', '전화번호', '차량번호'])
    df.to_excel(DATA_PATH, index=False)

def load_data():
    return pd.read_excel(DATA_PATH)

def save_data(df):
    df.to_excel(DATA_PATH, index=False)

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    if request.method == 'POST':
        input_number = request.form['car_number']
        if len(input_number) != 4 or not input_number.isdigit():
            result = '🚫 4자리 숫자를 입력해주세요.'
        else:
            df = load_data()
            df['뒤4자리'] = df['차량번호'].astype(str).str[-4:]
            match = df[df['뒤4자리'] == input_number]
            result = match.to_dict(orient='records') if not match.empty else '해당 차량이 존재하지 않습니다.'
    return render_template('index.html', result=result)

@app.route('/register', methods=['POST'])
def register():
    name = request.form['name']
    dept = request.form['dept']
    phone = request.form['phone']
    car_num = request.form['full_car_number']

    df = load_data()

    # 중복 체크 (차량번호 기준)
    if car_num in df['차량번호'].values:
        flash('이미 등록된 차량번호입니다.')
    else:
        new_row = {'이름': name, '소속': dept, '전화번호': phone, '차량번호': car_num}
        df = df.append(new_row, ignore_index=True)
        save_data(df)
        flash('차량 등록 완료!')

    return redirect('/')

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    if file and file.filename.endswith('.xlsx'):
        new_df = pd.read_excel(file)

        required_cols = {'이름', '소속', '전화번호', '차량번호'}
        if not required_cols.issubset(set(new_df.columns)):
            flash('엑셀 파일 형식이 잘못되었습니다.')
        else:
            df = load_data()

            # 중복 제거 및 병합
            df = pd.concat([df, new_df], ignore_index=True)
            df.drop_duplicates(subset=['차량번호'], keep='last', inplace=True)
            save_data(df)
            flash('엑셀 업로드 성공!')
    else:
        flash('xlsx 파일만 업로드 가능합니다.')

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
