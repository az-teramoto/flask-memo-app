from scorememo_app import app

if __name__ == '__main__':
    print("サーバ起動完了！")
    app.run(host="0.0.0.0", port=10000)