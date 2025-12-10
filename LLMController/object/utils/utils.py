from matplotlib import pyplot as plt
import numpy as np
import os
from rcon.source import Client
from collections import deque
import time
import json
import math
import pandas as pd
from collections import Counter


bot_name=''
neighbor_cache = {}
map=[]
rhs=[]
global_map = np.array([])
writetodb=False

import base64

def analyze_image(image_path):
    """
    使用 OpenAI LLM (如 gpt-4-vision-preview) 分析图片，返回物体名称
    """
    from openai import OpenAI
    from object.utils.args import openai_api_key, openai_base_url

    client = OpenAI(
        api_key=openai_api_key,
        base_url=openai_base_url
    )

    with open(image_path, "rb") as img_file:
        img_base64 = base64.b64encode(img_file.read()).decode("utf-8")

    prompt = (
        "Analyze only the information contained in the image. Do not add any extra content. "
        "If the image is likely from Minecraft, describe the object, person, animal, scene, or event using Minecraft-specific names and terms. "
        "Instructions: If the image contains an object, return only the name of the object. "
        "If it is a person, return only their gender and approximate age range. "
        "If it is an animal, return only the species and color. "
        "If it is a scene, return only the type and main features. "
        "If it is an event, return only the type of event and the participants. "
        "Always return only the main object or subject in the image, with no additional description."
    )
    response = client.chat.completions.create(
        model="gpt-4-vision-preview",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{img_base64}"
                        }
                    }
                ]
            }
        ],
        max_tokens=100
    )
    return response.choices[0].message.content.strip()

def plot_global_map(global_map, rhs, filename="global_map.png"):
    """
    根据 global_map 和 rhs 绘制图像，并保存为文件。

    global_map: np.array
        包含坐标和通行性数据的数组，格式为 [x, z, passability]。
    rhs: list
        已走路径的数据，格式为 ([x1, x2, ..., xn], [z1, z2, ..., zn])。
    filename: str
        保存图像的文件名，默认是 "global_map.png"。
    """
    x = global_map[:, 0]  
    z = global_map[:, 2]  
    passability = global_map[:, 3] 
    rhs_x = rhs[0]  
    rhs_z = rhs[1] 
    plt.figure(figsize=(10, 8))
    plt.scatter(x[passability == 0], z[passability == 0], c='blue', marker='o', s=50, label='Passable (Global Map)')
    plt.scatter(x[passability > 0], z[passability > 0], c='black', marker='o', s=50, label='Not Passable (Global Map)')
    plt.plot(rhs_x, rhs_z, color='green', marker='o', markersize=5, linestyle='-', linewidth=2, label='RHS Path')
    plt.title("Global Map with Path", fontsize=16)
    plt.xlabel("X Coordinate", fontsize=14)
    plt.ylabel("Z Coordinate", fontsize=14)
    plt.colorbar(label="Passability (0 = Passable, 1 = Not Passable)")
    plt.legend()
    plt.gca().invert_yaxis()
    plt.savefig(filename, dpi=300)

def count_block_ids(block_data):
    """
    统计方块 ID 及其数量
    :param block_data: 包含方块信息的列表，例如 [["MOSSY_COBBLESTONE", 353, 69, 384, 0], ...]
    :return: 一个字典，键为方块 ID，值为数量
    """
    # 提取方块 ID
    block_ids = [block[0] for block in block_data]
    
    # 使用 Counter 统计方块 ID 的数量
    block_count = Counter(block_ids)
    
    return dict(block_count)

#@DeprecationWarning
def neighbors_dir(bot_name,x,y,z,client): 
    '''
    插件方式读取
    获取指定坐标附近的方块信息,并且将数据合并到全局变量map中
    数据格式:
    [[id,x,y,z,passable]]
    map: [  ['DIRT', 236, 68, -55, 0], ['GRASS_BLOCK', 236, 69, -55, 0], 
            ['GRASS', 236, 70, -55, 1], ['DIRT', 236, 68, -54, 0], 
            ['GRASS_BLOCK', 236, 69, -54, 0], ['STONE', 236, 68, -53, 0], 
            ['DIRT', 236, 69, -53, 0], ['GRASS_BLOCK', 236, 70, -53, 0], 
            ['DIRT', 237, 68, -55, 0], ['GRASS_BLOCK', 237, 69, -55, 0], 
            ['DIRT', 237, 68, -54, 0], ['GRASS_BLOCK', 237, 69, -54, 0], 
            ['STONE', 237, 68, -53, 0], ['DIRT', 237, 69, -53, 0], 
            ['GRASS_BLOCK', 237, 70, -53, 0], ['GRASS_BLOCK', 238, 68, -55, 0], 
            ['DIRT', 238, 68, -54, 0], ['GRASS_BLOCK', 238, 69, -54, 0], 
            ['STONE', 238, 68, -53, 0], ['DIRT', 238, 69, -53, 0], 
            ['GRASS_BLOCK', 238, 70, -53, 0]]
    '''
    global map
    json_string = client.run(f"aicontroller:aictl whatisee {bot_name} 1 {x} {int(y)} {z}")
    data = json.loads(json_string)
    #print(f"{x} {int(y)} {z}")
    block_data = data['blockData']
    #print("block_data",block_data)
    map+=block_data
    return block_data

#def search_block(range):


'''def cache_region(x,z):
    region_dict={}
    mca_info=[]
    reg = blockhandler.handler(x, z,"/home/zyh/MC/1.20.1/world/region")
    chunk_x = math.floor(x / 16)
    chunk_z = math.floor(z / 16)
    region_x = math.floor(chunk_x / 32)
    region_z = math.floor(chunk_z / 32)
    mca_file = f"/home/zyh/MC/1.20.1/world/region/r.{region_x}.{region_z}.mca"
    mca_info.append(mca_file)
    print(mca_info)
    print(x,z)
    for i in mca_info:
        region_dict[i] = anvil.Region.from_file(i)
    print(region_dict)
    return region_dict'''


@DeprecationWarning
def get_nearby_block_data_from_dict(data, x, y, z):
    """
    已弃用
    从字典中查询附近的方块数据
    :param data: 方块数据字典，格式: { (x, y, z): [block_name, can_pass] }
    :param x: 查询中心的x坐标
    :param y: 查询中心的y坐标
    :param z: 查询中心的z坐标
    :return: 附近方块的字典，格式: { (x, y, z): [block_name, can_pass] }
    """
    nearby_data = []
    
    # 遍历相邻方块的坐标范围 (x-1, x+1), (y-1, y+1), (z-1, z+1)
    for dx in range(-1, 2):  # x - 1, x, x + 1
        for dy in range(-2, 3):  # y - 2, y - 1, y, y + 1, y + 2
            for dz in range(-1, 2):  # z - 1, z, z + 1
                # 计算相邻方块的坐标
                neighbor_x, neighbor_y, neighbor_z = x + dx, y + dy, z + dz
                # 如果相邻方块在字典中，添加到返回结果中
                if (neighbor_x, neighbor_y, neighbor_z) in data:
                    temp = [data[(neighbor_x, neighbor_y, neighbor_z)][0],neighbor_x, neighbor_y, neighbor_z,data[(neighbor_x, neighbor_y, neighbor_z)][1]]
                    nearby_data.append(temp)
    #print ("nearby_data",nearby_data)
    return nearby_data

def cov3dto2d(x, y, z,client):
        '''
        将3D地图转为2D，0为下一步可通过的节点
        senseMap(cov3dto2d(neighbors(x,y,z),x,y,z))
        real_list(sense)  [[519.  81.  18.   0.]
                            [520.  81.  18.   0.]
                            [521.  81.  18.   0.]
                            [519.  81.  19.   0.]
                            [520.  81.  19.   0.]
                            [521.  81.  19.   0.]
                            [519.  81.  20.   0.]
                            [520.  81.  20.   0.]
                            [521.  81.  20.   0.]]
        '''
        neighbor_block=neighbors_dir(bot_name,x, y, z,client)
        
        canPass = [np.inf] * 9  # 初始化9个方向的可通行性
        canPass = np.array(canPass)
        canPass[8] = 0
        # passMap 存储每个方向的可通行性结果
        passMap = []
        xz1 = []
        xzn1 = []
        x1z = []
        x1z1 = []
        x1zn1 = []
        xn1z = []
        xn1z1 = []
        xn1zn1 = []
        xz = []
        ny=y
        for block in neighbor_block:
            if block[1] == x and block[3] == z + 1 and block[4] == 0:  
                xz1.append(block)
            if block[1] == x and block[3] == z - 1 and block[4] == 0:  
                xzn1.append(block)
            if block[1] == x + 1 and block[3] == z and block[4] == 0:
                x1z.append(block)
            if block[1] == x - 1 and block[3] == z and block[4] == 0:
                xn1z.append(block)
            if block[1] == x + 1 and block[3] == z + 1 and block[4] == 0:
                x1z1.append(block)
            if block[1] == x + 1 and block[3] == z - 1 and block[4] == 0:
                x1zn1.append(block)
            if block[1] == x - 1 and block[3] == z + 1 and block[4] == 0:
                xn1z1.append(block)
            if block[1] == x - 1 and block[3] == z - 1 and block[4] == 0:
                xn1zn1.append(block)
            if block[1] == x and block[3] == z:
                xz.append(block)

    # 将各个方向的可通行性结果添加到 passMap 中


        passMap.append(xn1zn1)
        passMap.append(xzn1)
        passMap.append(x1zn1)
        passMap.append(xn1z)
        passMap.append(xz)
        passMap.append(x1z)
        passMap.append(xn1z1)
        passMap.append(xz1)
        passMap.append(x1z1)
        ceiling=False
        if len(passMap[8])>1:
            for k in range(len(passMap[8])):
                #print("passMap[8][k][2]: ",passMap[8][k][2] )
                if passMap[8][k][2]==y+2:   
                    ceiling=True
        #print("ceiling:",ceiling)
        # 检查 passMap 中每个方向的可通行性并更新 canPass 数组
        for i, block in enumerate(passMap):
            #print(block)
            if len(block) == 0:
                canPass[i] = np.inf  # 没有邻居时，设为不可通行
            else:
                hasFloor = 1
                for j in range(len(block)):
                    if len(block) == 1: 
                        if block[j][2] == y-1 or (block[j][2] == y) or block[j][2] == y-2:
                            canPass[i] = 0  # 可通行
                            break
                    else:
                        if block[j][2] == y-1:
                            hasFloor = 0
                            for k in range(len(block)):
                                if block[k][2] == y-3 and hasFloor==0:
                                    canPass[i] = np.inf  # 不可通行
                                    break
                        if block[j][2] == y+1 or (block[j][2] == y-3 and hasFloor==0):
                            canPass[i] = np.inf  # 不可通行
                            break
                        else:   
                            canPass[i] = 0
        directions = [
                [-1, -1], [0, -1], [1, -1],
                [-1, 0],  [0, 0], [1, 0],
                [-1, 1], [0, 1], [1, 1]
            ]
        real_list = []
        
        for i, passable in enumerate(canPass):
            dx, dz = directions[i]
            if passable == 0:
                flag=0
                for block in passMap[i]:
                    if block[2] == y:
                        ny=ny+1
                        break
                    if block[2] == y-1:
                        flag=1
                        ny=y
                    if block[2] == y-2 and flag!=1:
                        ny=y-1
            #print(np.array([x + dx, z + dz, passable]))
            real_list.append(([x + dx, ny, z + dz, passable]))
        real_list =np.array(real_list)
        #print(canPass_matrix)
        # 创建 xarray DataArray
        #canPass_array = xr.DataArray(canPass_matrix, coords=[ ('z', z_range),('x', x_range)], dims=['z', 'x'])
        #print("real_list(sense) ",real_list)
        # 返回 DataArray

        return real_list

'''def search_block(x,y,z,radius,id):

'''
def passlist(real_list):
    passlist_queue = deque()

    for element in real_list:
        if element[3] == 0.0:
            passlist_queue.append(element)

    return passlist_queue

def extend_map(sense, global_map):
    """
    sense: 感知到的地图, np.array
    global_map: 全局地图, np.array
    """
    # 如果 global_map 为空，直接将 sense 作为新的 global_map
    if global_map.size == 0:
        global_map = sense
    else:
        # 遍历 sense 中的每个位置
        for i in range(sense.shape[0]):
            sense_x, sense_z = sense[i][0], sense[i][2]
            found = False  # 用来标记是否找到匹配的元素

            # 遍历 global_map 中的每个位置
            for j in range(global_map.shape[0]):
                global_x, global_z = global_map[j][0], global_map[j][2]

                # 如果找到了匹配的坐标，更新 global_map 中对应的值
                if sense_x == global_x and sense_z == global_z:
                    global_map[j] = sense[i]
                    found = True
                    break

            # 如果没有找到匹配的元素，则将该元素添加到 global_map 中
            if not found:
                global_map = np.append(global_map, [sense[i]], axis=0)

    return global_map

import difflib,re

def extract_para(block_data_string, arg, para):
    """
    检查方块数据字符串中是否存在指定的参数和值
    :param block_data_string: 方块数据字符串，例如 "CraftBlockData{minecraft:wheat[age=1]}"
    :param arg: 参数名称，例如 "age"
    :param para: 参数值，例如 "1"
    :return: 如果存在 arg=para，返回 True，否则返回 False
    """
    #print("block_data_string:", block_data_string)
    match = re.search(rf"{arg}={para}", block_data_string)  # 匹配 arg=para
    return bool(match) 

def bfs(origin, block_id, range_radius, arg = None, para=None, client= None):
    """
    查找给定范围内指定 ID 的方块。

    :param origin: 起点坐标 (x, y, z)
    :param block_id: 目标方块的 ID
    :param range_radius: 查找范围半径
    :return: 二维数组，格式 [['ID', x, y, z, meta]]
    """
    '''visited = set()
    result = []  # 用于存储符合条件的方块信息
    queue = deque([(x, y, z)])  # BFS 队列'''
    sx,sy,sz=origin
    '''visited = set()
    queue = deque([(sx, sy, sz)])'''
    def add_occupied_to_farmland(meta_str,data):
        match = re.search(r'(CraftBlockData\{minecraft:farmland\[)([^\]]*)(\]\})', meta_str)
        if match:
            prefix, params, suffix = match.groups()
            params_list = [p.strip() for p in params.split(',') if p.strip()]
            has_occupied = any(p.startswith('occupied=') for p in params_list)
            if not has_occupied:
                params_list.append(f'occupied={data}')
            else:
                params_list = [p if not p.startswith('occupied=') else 'occupied={data}' for p in params_list]
            new_params = ','.join(params_list)
            return f"{prefix}{new_params}{suffix}"
        return meta_str
    #print((client.run(command)))
    json_string = client.run(f"aicontroller:aictl whatisee {bot_name} {range_radius} {sx} {sy} {sz}")
    #print(f"Command output: {json_string}")
    data = json.loads(json_string)
    #print(data)
    block_data = data['blockData']
    #print(block_data)
    df = pd.DataFrame([row for row in block_data], columns=["id", "x", "y", "z", "P", "meta"])
    df = df.set_index("id")
    '''duplicate_counts = df.groupby(["id", "x", "y", "z", "meta"]).size().reset_index(name='count')
    print(duplicate_counts)'''
    #print(df.index) 
    block_id = block_id.upper()
    id_list = [row[0] for row in block_data]
    closest_matches = difflib.get_close_matches(block_id, id_list, n=1, cutoff=0.8)  # 取最接近的匹配项
    
    # 如果没有找到匹配项，尝试部分匹配
    if not closest_matches:
        partial_matches = [id for id in id_list if block_id in id]
        if partial_matches:
            matched_block_id = partial_matches[0]  # 取第一个部分匹配的项
        else:
            return []
    else:
        matched_block_id = closest_matches[0]  # 使用最接近的匹配项
    
    print(f"Matched item: {matched_block_id}")
    try:
        rows = df.loc[matched_block_id]
        #print(rows)
        block_data = df.values if isinstance(df, pd.DataFrame) else np.array(df)
        if rows.values.tolist() == []:
            return ("Block ID not found in the map!")
        if arg is not None and para is not None:
            if matched_block_id == 'FARMLAND':
                if isinstance(rows.values.tolist(), list):
                    #print(rows.values.tolist())
                    temp = rows.values.tolist()
                    for block in temp:
                            upper_block = whatisthis([block[0], block[1]+1, block[2]])
                            print("upper_block:", upper_block)
                            if 'AIR' in str(upper_block):
                                attribute = block[4]
                                attribute = add_occupied_to_farmland(attribute,0)
                                block[4] = attribute
                            else:
                                attribute = block[4]
                                attribute = add_occupied_to_farmland(attribute,1)
                                block[4] = attribute

                filtered_temp = [block for block in temp if extract_para(block[4], arg, para)]
                return filtered_temp
            filtered_df = rows[rows["meta"].apply(lambda meta: extract_para(meta, arg, para))]
            return filtered_df.values.tolist()
            #print("filtered_df=",filtered_df)
            #print("\n")
        if matched_block_id == 'FARMLAND':
                if isinstance(rows.values.tolist(), list):
                    #print(rows.values.tolist())
                    temp = rows.values.tolist()
                    for block in temp:
                            upper_block = whatisthis([block[0], block[1]+1, block[2]])
                            #print("upper_block:", upper_block)
                            if 'AIR' in str(upper_block):
                                attribute = block[4]
                                attribute = add_occupied_to_farmland(attribute,0)
                                block[4] = attribute
                            else:
                                attribute = block[4]
                                attribute = add_occupied_to_farmland(attribute,1)
                                block[4] = attribute

                filtered_temp = [block for block in temp]
                return filtered_temp
        return rows.values.tolist()
    except KeyError:
        print("Block ID not found in the map!")
        return []
    
    '''while queue:
        current_block = queue.popleft()
        #print(f"Current block: {current_block}")
        cx, cy, cz = current_block
        cx, cy, cz = int(cx), int(cy), int(cz)
        # 如果超出范围，跳过
        if abs(cx - x) > range_radius or abs(cz - z) > range_radius:
            #print("range exceed!")
            continue
        if current_block in visited:
            #print("visited!")
            continue
        visited.add(current_block)
        #print(f"Visiting block at: {current_block}")
        if block_data[0][0] == block_id:
            result.append([block_data[0][0], cx, cy, cz])
        #global_map.append(current_block)
        #start_time = time.time()
        temp=cov3dto2d(cx, cy, cz)
        #print("neighbors_list",neighbors_list)
        #print(neighbors_list)
        for neighbor in temp:
            neighbor_coords = (neighbor[0], neighbor[1], neighbor[2])
            if neighbor_coords not in visited:
                queue.append(neighbor_coords)
        global_map=extend_map(temp,global_map)
        #end_time = time.time()
        #print(f"Time taken : {end_time - start_time} seconds")'''

class A_Star:
    def __init__(self,client,ox=[],oy=[],resolution=1,rr=1):
        """
        初始化,网格大小为2*(abs(sx-gx))*2*(abs(sz-gz))
        """
        '''self.min_x, self.min_z = min(sx,gx), min(sz,gz)
        self.max_x, self.max_z = max(sx,gx), max(sz,gz)'''
        self.resolution = resolution
        self.rr = rr
        self.min_x, self.min_z = 0, 0
        self.max_x, self.max_z = 0, 0
        self.obstacle_map = None
        self.x_width, self.z_width = 0, 0
        self.motion = self.get_motion_model()
        self.client = client
        #self.calc_obstacle_map(ox, oy)

        
    def calc_grid_index(self, node):
            return (node.z - self.min_z) * self.x_width + (node.x - self.min_x)
    class Node:
        """定义搜索区域节点类,每个Node都包含坐标x和z, 移动代价cost和父节点索引。
        """
        def __init__(self, x, y, z, cost, parent_index):
            self.x = x  # index of grid
            self.y = y  # index of grid
            self.z = z  # index of grid
            self.cost = abs(cost)
            self.parent_index = parent_index

        def __str__(self):
            return str(self.x) + "," + str(self.z) + "," + str(
                self.cost) + "," + str(self.parent_index)

    
    @staticmethod
    def calc_heuristic(n1, n2):
        """计算启发函数

        Args:
            n1 (_type_): _description_
            n2 (_type_): _description_

        Returns:
            _type_: _description_
        """
        w = 1.0  # weight of heuristic
        d =abs( w * math.hypot(n1.x - n2.x, n1.z - n2.z))
        #print(d)
        return d
    
    def calc_final_path(self, goal_node, closed_set):
        # generate final course
        rx, rz = [goal_node.x], [goal_node.z]
        parent_index = goal_node.parent_index
        while parent_index != -1:
            n = closed_set[parent_index]
            rx.append(n.x)
            rz.append(n.z)
            parent_index = n.parent_index

        return rx, rz
    def calc_grid_position(self, index, min_position):
        """
        calc grid position

        :param index:
        :param min_position:
        :return:
        """
        pos = index * self.resolution + min_position
        return pos
    def verify_node(self, node):
        px = self.calc_grid_position(node.x, self.min_x)
        pz = self.calc_grid_position(node.z, self.min_z)

        if px < self.min_x:
            return False
        elif pz < self.min_z:
            return False
        elif px >= self.max_x:
            return False
        elif pz >= self.max_z:
            return False

        # collision check
        if self.obstacle_map[node.x][node.z]:
            return False

        return True
    
    def calc_obstacle_map(self, ox, oz):

        '''self.min_x = round(min(ox))
        self.min_z = round(min(oz))
        self.max_x = round(max(ox))
        self.max_z = round(max(oz))
        #print("min_x:", self.min_x)
        #print("min_z:", self.min_z)
        #print("max_x:", self.max_x)
        #print("max_z:", self.max_z)

        self.x_width = round((self.max_x - self.min_x) / self.resolution)
        self.y_width = round((self.max_z - self.min_z) / self.resolution)'''
        #print("x_width:", self.x_width)
        #print("z_width:", self.z_width)

        # obstacle map generation
        self.obstacle_map = [[False for _ in range(self.z_width)]
                             for _ in range(self.x_width)]
        for ix in range(self.x_width):
            x = self.calc_grid_position(ix, self.min_x)
            for iz in range(self.z_width):
                z = self.calc_grid_position(iz, self.min_z)
                for iox, ioz in zip(ox, oz):
                    ix = self.calc_xy_index(iox, self.min_x)
                    iz = self.calc_xy_index(ioz, self.min_z)
                    d = math.hypot(iox - x, ioz - z)
                    if d <= self.rr:
                        self.obstacle_map[ix][iz] = True
                        break

    def calc_xy_index(self, position, min_pos):
        return round((position - min_pos) / self.resolution)

    @staticmethod
    def get_motion_model():
        # dx, dz, cost
        motion = [
                [-1, -1, 1.2], [0, -1, 1], [1, -1, 1.2],
                [-1, 0, 1], [0, 0, 1], [1, 0, 1],
                [-1, 1, 1.2], [0, 1, 1], [1, 1, 1.2]
                ]

        return motion

    def planning(self, sx, sy, sz, gx, gy, gz):

        
        """
        A star path search
        输入起始点和目标点的坐标(sx,sz)和(gx,gz)，
        最终输出的结果是路径包含的点的坐标集合rx和rz。
        input:
            s_x: start x position [m]
            s_z: start z position [m]
            gx: goal x position [m]
            gz: goal z position [m]

        output:
            rx: x position list of the final path
            rz: z position list of the final path
        """
        global global_map
        start_node = self.Node(sx, sy, sz, 0.0, -1)
        goal_node  = self.Node(gx, gy, gz, 0.0, -1)
        ox,oz=[],[]
        self.min_x = round(min(sx,gx))/4
        self.min_z = round(min(sz,gz))/4
        self.max_x = round(max(sx,gx))*4
        self.max_z = round(max(sz,gz))*4
        #print("min_x:", self.min_x)
        #print("min_z:", self.min_z)
        #print("max_x:", self.max_x)
        #print("max_z:", self.max_z)

        self.x_width = round((self.max_x - self.min_x) / self.resolution)*2
        self.y_width = round((self.max_z - self.min_z) / self.resolution)*2
        open_set, closed_set = dict(), dict()
        open_set[self.calc_grid_index(start_node)] = start_node

        while 1:
            if len(open_set) == 0:
                print("Open set is empty..")
                rx, rz = self.calc_final_path(goal_node, closed_set)
                print(rx, rz)
                break

            c_id = min(open_set, key=lambda o: abs(open_set[o].cost + self.calc_heuristic(goal_node, open_set[o])))
            #print("c_id: ", c_id)
            current = open_set[c_id]

            # 通过追踪当前位置current.x和current.y来动态展示路径寻找
            if abs(current.x - goal_node.x) <=1 and abs(current.z - goal_node.z) <=1 :
                print("Find goal")
                goal_node.parent_index = current.parent_index
                goal_node.cost = current.cost
                print("goal_node.cost", goal_node.cost)
                break

            # Remove the item from the open set
            del open_set[c_id]

            # Add it to the closed set
            closed_set[c_id] = current

            # expand_grid search grid based on motion model
            temp=cov3dto2d(current.x, current.y, current.z, self.client)
            global_map=extend_map(temp,global_map)
            #print("Visting:",current.x, current.y, current.z)
            for i, _ in enumerate(self.motion):
                if(temp[i][3]!=0):
                    ox.append(temp[i][0])
                    oz.append(temp[i][2])
                    self.calc_obstacle_map(ox, oz)
                    continue
                node = self.Node(current.x + self.motion[i][0],
                                 temp[i][1],
                                 current.z + self.motion[i][1],
                                 current.cost + self.motion[i][2], c_id)
                #print("node",node)
                n_id = self.calc_grid_index(node)

                # If the node is not safe, do nothing
                '''if not self.verify_node(node):
                    print("if not self.verify_node(node)")
                    continue'''

                if n_id in closed_set:
                    #print(f"if {n_id} in closed_set")
                    continue

                if n_id not in open_set:
                    open_set[n_id] = node  # discovered a new node
                else:
                    if open_set[n_id].cost > node.cost:
                        # This path is the best until now. record it
                        open_set[n_id] = node

        rx, rz = self.calc_final_path(goal_node, closed_set)

        return rx, rz
    def execute(self,sx, sy, sz, gx, gy, gz):
            rhs=self.planning(sx, sy, sz, gx, gy, gz)
            #plot_global_map(global_map,rhs)
            rhs_new=list(zip(rhs[0],rhs[1]))[::-1][:]
            print("rhs_new=",rhs_new)
            player_location_prev=[0,0,0]
            for i in range(len(rhs_new)-1):
                command = f"aictl whereami {bot_name}"
                player_location=((eval(self.client.run(command))))
                response=self.client.run(command)
                #print(response)
                command = f"player {bot_name} look at {rhs_new[i][0]} {player_location[1]+1} {rhs_new[i][1]}"
                response=self.client.run(command)
                #print(response)
                command = f"player {bot_name} move forward"
                #print(command)
                self.client.run(command)
                count=0
                while(1):
                    command = f"aictl whereami {bot_name}"
                    player_location=((eval(self.client.run(command))))
                    command = f"player {bot_name} look at {rhs_new[i][0]} {player_location[1]+1.5} {rhs_new[i][1]}"
                    self.client.run(command)
                    #print("target:",rhs_new[i][0],rhs_new[i][1])
                    '''command = f"aictl showpath {bot_name} {int(rhs_new[i+1][0])} {int(player_location[1]+1)} {int(rhs_new[i+1][1])}"
                    self.client.run(command)'''
                    #print("player location:",player_location)
                    if player_location[0]==player_location_prev[0] and player_location[2]==player_location_prev[2]: #面前被阻挡
                        count += 1
                        if count>2:
                            #print("player location",player_location)
                            #print("prev location:",player_location_prev)
                            command = f"player {bot_name} jump"
                            self.client.run(command)
                            count=0
                    player_location_prev=player_location
                    if player_location[0]==rhs_new[i][0] and player_location[2]==rhs_new[i][1]: #到达当前目的地
                        command = f"player {bot_name} stop"
                        self.client.run(command)
                        break
                    time.sleep(0.2)
                #print(player_location)
                #print(node)
            return rhs

def dig(bot_name,goal_location):
    """
    挖掘指定方块,先导航到附近两格区域
    """
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    with Client(host, port, passwd=password) as client:
        guide(bot_name,goal_location)
        gx, gy, gz = goal_location[:3]
        command = f"aictl getboxcenter {bot_name} {gx} {gy} {gz}"
        g1x, g1y, g1z = eval(client.run(command))
        print("goal_location",goal_location)
        command = f"player {bot_name} look at {g1x} {g1y} {g1z}"
        client.run(command)
        command = f"aictl gettargetblock {bot_name}"
        targetblock = eval(client.run(command))
        
        target_y = abs((g1y-gy)*2)+gy
        if targetblock != goal_location:
            command = f"tp {bot_name} {g1x} {target_y} {g1z}"
            client.run(command)
            command = f"player {bot_name} look at {g1x} {g1y} {g1z}"
            client.run(command)
            print("g1x,g1y,g1z",g1x,g1y,g1z)
        
        command = f"aictl whatisthis {gx} {gy} {gz}"
        json_string = client.run(command)
        print("json_string",json_string)
        data = json.loads(json_string)
        #print(f"{x} {int(y)} {z}")
        block_data = data['blockData']
        print("block_data=",block_data)
        if block_data[0][0] != "AIR":
                command = f"player {bot_name} attack continuous"
                client.run(command)
                count = 0
                while True:
                    command = f"aictl whatisthis {gx} {gy} {gz}"
                    json_string = client.run(command)
                    data = json.loads(json_string)
                    #print(f"{x} {int(y)} {z}")
                    block_data = data['blockData']
                    #print("block_data=",block_data)
                    if block_data[0][0] == "AIR":
                        print("count: ",count)
                        break
                    count += 1
                    time.sleep(0.2)
                command = f"player {bot_name} stop"
                client.run(command)
        else:
                command = f"player {bot_name} stop"
                client.run(command)
                return "The block not exists."





def guide(bot_name1,goal_location):  
        """
        导航到指定位置
        """
        global bot_name
        bot_name = bot_name1
        host = '127.0.0.1'
        port = 25575 
        password = '123'
        with Client(host, port, passwd=password) as client:
            global global_map,map,rhs
            command = f"player {bot_name} stop"
            client.run(command)
            command = f"aictl whereami {bot_name}"
            player_location=((eval(client.run(command))))
            global_map = np.array(global_map)
            gx, gy, gz = goal_location[:3]
            sx, sy, sz=player_location
            #region_dict= cache_region(sx,sz)
            a_star = A_Star(client=client)
            rhs=a_star.execute(sx, sy, sz, gx, gy, gz)
            return rhs
            #print(global_map)
            


def search(bot_name, item, range,arg = None, para = None):
    host = '127.0.0.1'
    port = 25575 
    password = '123'

    
    with Client(host, port, passwd=password) as client:
        command = f"aictl whereami {bot_name}"
        player_location = eval(client.run(command))
        result = bfs(player_location, item, range, arg, para, client)
        if not result:
            if arg is not None and para is not None:
                return f"Item '{item}' with {arg}={para} not found in the map!"
            else:
                return f"Item '{item}' not found in the map!"
        


        print("result:", result)
        
    return result

def see_accuracy(bot_name, range):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"aictl whereami {bot_name}"
        player_location = eval(client.run(command))
        sx,sy,sz = player_location
        command = f"aictl whatisee {bot_name} {range} {sx} {sy} {sz}"
        
        return (client.run(command))

def see(bot_name, range):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"aictl whereami {bot_name}"
        player_location = eval(client.run(command))
        sx,sy,sz = player_location
        command = f"aictl whatisee {bot_name} {range} {sx} {sy} {sz}"
        block_count = count_block_ids(json.loads(client.run(command))["blockData"])
        return (block_count)

def msg(bot_name,message):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    print("saying...")
    with Client(host, port, passwd=password) as client:
        command = f"aicontroller:aictl say {bot_name} {message.replace('\\','')}"
        return client.run(command)

def say(message="null",bot_name="Test"):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    print("saying...")
    with Client(host, port, passwd=password) as client:
        command = f"aicontroller:aictl say {bot_name} {message}"
        return client.run(command)
    
def status(bot_name="Test"):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"aicontroller:aictl status {bot_name}"
        return client.run(command)

def switch(bot_name="Test",slot=0):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"aicontroller:aictl switch {bot_name} {slot} "
        return client.run(command)

def interact(goal_location,bot_name="Test"):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    with Client(host, port, passwd=password) as client:
        gx, gy, gz = goal_location[:3]
        guide(bot_name,goal_location)
        command = f"aictl getboxcenter {bot_name} {gx} {gy} {gz}"
        g1x, g1y, g1z = eval(client.run(command))
        command = f"aictl whereami {bot_name}"
        player_location=((eval(client.run(command))))
        command = f"player {bot_name} look at {g1x} {g1y} {g1z}"
        client.run(command)
        command = f"aictl gettargetblock {bot_name}"
        targetblock =eval(client.run(command))
        if targetblock != goal_location:
            command = f"aictl getboxcenter {bot_name} {gx} {gy} {gz}"
            g1x, g1y, g1z = eval(client.run(command))
            target_y = abs((g1y-gy)*2)+gy
            command = f"tp {bot_name} {g1x} {target_y} {g1z}"
            client.run(command)
        command = f"player {bot_name} look at {g1x} {g1y} {g1z}"
        client.run(command)
        command = f"player {bot_name} use once"
        client.run(command)
        time.sleep(0.5)
        return whatisthis(goal_location)
    
def use(bot_name="Test"):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"player {bot_name} use once"
        return client.run(command)
    
def drop(bot_name="Test"):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"player {bot_name} dropStack mainhand"
        return client.run(command)

def whatisthis(goal_location):
    host = '127.0.0.1'
    port = 25575 
    password = '123'
    with Client(host, port, passwd=password) as client:
        gx, gy, gz = goal_location[:3]
        command = f"aictl whatisthis {gx} {gy} {gz}"
        client.run(command)
        return client.run(command)
    
def getchestinfo(bot_name, chest_x, chest_y, chest_z):
    """
    获取指定坐标箱子的物品信息
    """
    host = '127.0.0.1'
    port = 25575
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"aictl getchestinfo {bot_name} {chest_x} {chest_y} {chest_z}"
        return client.run(command)

def getfurnaceinfo(bot_name, furnace_x, furnace_y, furnace_z):
    """
    获取指定坐标熔炉的物品信息
    """
    host = '127.0.0.1'
    port = 25575
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"aictl getfurnaceinfo {bot_name} {furnace_x} {furnace_y} {furnace_z}"
        return client.run(command)

def chest2inv(bot_name, chest_x, chest_y, chest_z, chest_slot, player_slot):
    """
    将箱子指定槽位物品移入玩家背包指定槽位
    """
    host = '127.0.0.1'
    port = 25575
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"aictl chest2inv {bot_name} {chest_x} {chest_y} {chest_z} {chest_slot} {player_slot}"
        return client.run(command)

def inv2chest(bot_name, chest_x, chest_y, chest_z, player_slot, chest_slot):
    """
    将玩家背包指定槽位物品移入箱子指定槽位
    """
    host = '127.0.0.1'
    port = 25575
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"aictl inv2chest {bot_name} {chest_x} {chest_y} {chest_z} {player_slot} {chest_slot}"
        return client.run(command)

def furnace2inv(bot_name, furnace_x, furnace_y, furnace_z, furnace_slot, player_slot):
    """
    将熔炉指定槽位物品移入玩家背包指定槽位
    """
    host = '127.0.0.1'
    port = 25575
    password = '123'
    if furnace_slot == "input":
        furnace_slot = 0
    if furnace_slot == "output":
        furnace_slot = 2
    if furnace_slot == "fuel":
        furnace_slot = 1
    with Client(host, port, passwd=password) as client:
        command = f"aictl furnace2inv {bot_name} {furnace_x} {furnace_y} {furnace_z} {furnace_slot} {player_slot}"
        return client.run(command)

def inv2furnace(bot_name, furnace_x, furnace_y, furnace_z, player_slot, furnace_slot):
    """
    将玩家背包指定槽位物品移入熔炉指定槽位
    """
    if furnace_slot == "input":
        furnace_slot = 0
    if furnace_slot == "output":
        furnace_slot = 2
    if furnace_slot == "fuel":
        furnace_slot = 1
    host = '127.0.0.1'
    port = 25575
    password = '123'
    with Client(host, port, passwd=password) as client:
        command = f"aictl inv2furnace {bot_name} {furnace_x} {furnace_y} {furnace_z} {player_slot} {furnace_slot}"
        return client.run(command)

def extract_think_and_output(text):
    output_content = re.split(r"</think>", text, maxsplit=1)
    output_content = output_content[1].strip() if len(output_content) > 1 else ""
    return output_content

if __name__ == "__main__":
    
    print(say())
    
        #plot_global_map(global_map,[player_location[0],player_location[2]])
    #print(global_map)
    