'''数据库操作'''
import pymysql
import time
import hashlib
import requests
import numpy as np
from dbutils.pooled_db import PooledDB
import threading
def conndb(host,user,password,database):      
    try:
        conn = pymysql.connect(host=host, user=user, password=password, database=database)
        print("Database connection successful")
        return conn
    except pymysql.MySQLError as e:
        print(f"Error connecting to the database: {e}")
        return f"Error connecting to the database: {e}"


def get_nearby_block_data(cursor,x, y, z):

    #print("x, y, z",x, y, z)
    cursor.execute("""
        SELECT blockid, blockX, blockY, blockZ, playerX, playerY, playerZ, canPass 
        FROM blockdata 
        WHERE (blockX BETWEEN %s AND %s) 
        AND (blockY BETWEEN %s AND %s)
        AND (blockZ BETWEEN %s AND %s);
    """, (x - 1, x + 1, y - 2, y + 2, z - 1, z + 1))
    
    # 获取查询结果
    result = cursor.fetchall()

    # 初始化一个空的三维数组，根据查询范围来确定大小
    # 使用字典存储数据 {blockX: {blockY: {blockZ: [data]}}}
    data = {}
    
    #print("result,",result)
    buffer_X=[]
    buffer_Y=[]
    buffer_Z=[]
    buffer_Pass=[]
    buffer_ID=[]
    for row in result:
        
        buffer_ID.append(row[0])
        buffer_X.append(row[1])
        buffer_Y.append(row[2])
        buffer_Z.append(row[3])
        buffer_Pass.append(row[7])
        
    data=list(zip(buffer_ID,buffer_X, buffer_Y, buffer_Z, buffer_Pass))
    print("data,",data)    

    
    return data

def fetch_exists_data(cursor,sx, sy, sz, gx, gy, gz):
    # 连接数据库

    #print("x, y, z",x, y, z)
    # 执行查询
    if sx > gx:
        sx, gx = gx, sx
    if sz > gz:
        sz, gz = gz, sz
    cursor.execute("""
        SELECT blockid, blockX, blockY, blockZ, playerX, playerY, playerZ, canPass 
        FROM blockdata 
        WHERE (blockX BETWEEN %s AND %s)
        AND (blockZ BETWEEN %s AND %s);
    """, (sx-10, gx+10, sz-10, gz+10))
    
    # 获取查询结果
    result = cursor.fetchall()
    # 初始化一个空的三维数组，根据查询范围来确定大小
    # 使用字典存储数据 {blockX: {blockY: {blockZ: [data]}}}
    data = {}
    
    #print("result,",result)
    for row in result:
        
        block_id = row[0]
        block_x = row[1]
        block_y = row[2]
        block_z = row[3]
        can_pass = row[7]
        data[(block_x, block_y, block_z)] = [block_id, can_pass]
    # 打印查看字典内容
    print("data:", data)
    return data

def datawrite(data,cursor):
    blockid=data[0]
    blockX=data[1]
    blockY=data[2]
    blockZ=data[3]
    canPass=data[4]
    #print(data)

    # 查询是否存在记录
    cursor.execute("""
        SELECT id FROM blockdata 
        WHERE blockX = %s AND blockY = %s AND blockZ = %s AND blockid = %s;
    """, (blockX, blockY, blockZ, blockid))

    # 获取查询结果
    isExists = cursor.fetchall()

    # 如果查询结果为空，则插入新记录
    if len(isExists) == 0:
        cursor.execute("""
            INSERT INTO blockdata (blockid, blockX, blockY, blockZ, canPass) 
            VALUES (%s, %s, %s, %s, %s);
        """, (blockid, blockX, blockY, blockZ, canPass))
    cursor.execute("""
        SELECT id FROM blockdata 
        WHERE blockX = 0 AND blockY = 0 AND blockZ = 0;
    """)

    # 提交插入操作



# 创建数据库连接池
class DatabasePool:
    def __init__(self, host="ctrl.zyh111.icu", user= "root", password="AaPassword123@114514", database="mcmap", pool_size=10):
        self.pool = PooledDB(
            creator=pymysql,  # 使用 pymysql 作为数据库连接
            maxconnections=pool_size,  # 最大连接数
            mincached=2,  # 最小空闲连接数
            maxcached=5,  # 最大空闲连接数
            blocking=True,  # 如果连接池已经满了，是否阻塞
            maxshared=3,  # 共享连接数
            host=host,
            user=user,
            password=password,
            database=database,
            charset='utf8mb4'
        )

    def get_connection(self):
        return self.pool.connection()

# 数据写入线程
class DataWriteThread(threading.Thread):
    def __init__(self, data_chunk, db_pool):
        threading.Thread.__init__(self)
        self.data_chunk = data_chunk
        self.db_pool = db_pool

    def run(self):
        conn = self.db_pool.get_connection()
        cursor = conn.cursor()
        
        for data in self.data_chunk:
            #print(data)
            self.datawrite(data, cursor)

        conn.commit()
        cursor.close()
        conn.close()

    def datawrite(self, data, cursor):
        #print(data)
        blockid, blockX, blockY, blockZ, canPass = data
        
        # 查询是否存在记录
        cursor.execute("""
            SELECT id FROM blockdata 
            WHERE blockX = %s AND blockY = %s AND blockZ = %s AND blockid = %s;
        """, (blockX, blockY, blockZ, blockid))

        isExists = cursor.fetchall()

        # 如果查询结果为空，则插入新记录
        if len(isExists) == 0:
            cursor.execute("""
                INSERT INTO blockdata (blockid, blockX, blockY, blockZ, canPass) 
                VALUES (%s, %s, %s, %s, %s);
            """, (blockid, blockX, blockY, blockZ, canPass))

        cursor.execute("""
            SELECT id FROM blockdata 
            WHERE blockX = 0 AND blockY = 0 AND blockZ = 0;
        """)

def chunk_data(data, chunk_size):
    """将数据分割成多个块"""
    for i in range(0, len(data), chunk_size):
        yield data[i:i + chunk_size]

def multi_threaded_datawrite(map_data, db_pool, chunk_size=100):
    threads = []
    
    # 将 map_data 切割成块
    map_chunks = chunk_data(map_data, chunk_size)
    # 启动线程处理每个数据块
    for chunk in map_chunks:
        thread = DataWriteThread(chunk, db_pool)
        threads.append(thread)
        thread.start()
    
    # 等待所有线程完成
    for thread in threads:
        thread.join()

    print("All data chunks have been written.")


