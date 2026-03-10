from scorememo_app import app

if __name__ == '__main__':
    print("サーバ起動完了！ http://127.0.0.1:5000 でアクセスできます")
    print("終了するには Ctrl+C を押してください")
    app.run()