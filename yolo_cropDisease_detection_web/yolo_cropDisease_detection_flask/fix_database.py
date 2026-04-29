import pymysql

# 数据库连接配置
db_config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'database': 'cropdisease',
    'charset': 'utf8mb4'
}

def fix_database():
    try:
        # 连接数据库
        connection = pymysql.connect(**db_config)
        print("Successfully connected to the database")
        
        with connection.cursor() as cursor:
            # 修改 imgrecords 表的 label 字段为 TEXT
            print("Altering imgrecords table...")
            sql_img = "ALTER TABLE imgrecords MODIFY COLUMN label TEXT;"
            cursor.execute(sql_img)
            
            # 修改 videorecords 表的 label 字段为 TEXT (预防视频检测也报错)
            print("Altering videorecords table...")
            try:
                sql_video = "ALTER TABLE videorecords MODIFY COLUMN label TEXT;"
                cursor.execute(sql_video)
            except:
                print("Info: videorecords table does not have label column or already altered")

            # 修改 camerarecords 表
            try:
                print("Altering camerarecords table...")
                sql_camera = "ALTER TABLE camerarecords MODIFY COLUMN label TEXT;"
                cursor.execute(sql_camera)
            except:
                print("Info: camerarecords table does not have label column or already altered")
                
        connection.commit()
        print("Database fields expanded successfully!")
        
    except Exception as e:
        print(f"Error fixing database: {e}")
    finally:
        if 'connection' in locals():
            connection.close()

if __name__ == "__main__":
    fix_database()
