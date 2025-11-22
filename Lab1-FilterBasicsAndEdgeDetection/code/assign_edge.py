from PIL import Image # pillow package
import numpy as np
from scipy import ndimage

def read_img_as_array(file):
    '''read image and convert it to numpy array with dtype np.float64'''
    img = Image.open(file)
    arr = np.asarray(img, dtype=np.float64)
    return arr

def save_array_as_img(arr, file):
    
    # make sure arr falls in [0,255]
    min, max = arr.min(), arr.max()
    if min < 0 or max > 255:
        arr = (arr - min)/(max-min)*255

    arr = arr.astype(np.uint8)
    img = Image.fromarray(arr)
    img.save(file)

def show_array_as_img(arr):
    min, max = arr.min(), arr.max()
    if min < 0 or max > 255:  # make sure arr falls in [0,255]
        arr = (arr - min)/(max-min)*255

    arr = arr.astype(np.uint8)
    img = Image.fromarray(arr)
    img.show()

def rgb2gray(arr):
    R = arr[:, :, 0] # red channel
    G = arr[:, :, 1] # green channel
    B = arr[:, :, 2] # blue channel
    gray = 0.2989*R + 0.5870*G + 0.1140*B
    return gray

#########################################
## Please complete following functions ##
#########################################

def sobel(arr):
    '''Apply sobel operator on arr and return the result.'''
    # TODO: Please complete this function.
    # your code here
    smoothed = gaussian_filter(arr, 2)
    Gx = ndimage.sobel(smoothed, axis=0)  # 水平梯度
    Gy = ndimage.sobel(smoothed, axis=1)  # 垂直梯度 
    G = np.sqrt(Gx**2 + Gy**2)   

    return G, Gx, Gy

def nonmax_suppress(G, Gx, Gy):
    '''Suppress non-max value along direction perpendicular to the edge.'''
    # 检查形状是否匹配
    assert G.shape == Gx.shape
    assert G.shape == Gy.shape
    # TODO: Please complete this function.
    # your code here
    theta = np.arctan2(Gy, Gx) * 180 / np.pi
    # print(theta.shape)
    suppressed_G = np.zeros_like(G)

    for i in range(1, theta.shape[0]-1):
        for j in range(1, theta.shape[1]-1):
            current_g = G[i, j]
            current_theta = theta[i, j]

            if ((-22.5 <= current_theta <= 22.5) or 
                (157.5 <= current_theta <= 180) or 
                (-180 <= current_theta <= -157.5)):
                # 情况1：水平方向
                N1 = G[i, j+1]  # 右邻居
                N2 = G[i, j-1]  # 左邻居

            elif ((22.5 <= current_theta <= 67.5) or 
                (-157.5 <= current_theta <= -112.5)):
                # 情况2：45度方向
                N1 = G[i+1, j+1]  # 右下邻居
                N2 = G[i-1, j-1]  # 左上邻居

            elif ((67.5 <= current_theta <= 112.5) or 
                (-112.5 <= current_theta <= -67.5)):
                # 情况3：垂直方向
                N1 = G[i+1, j]  # 下邻居
                N2 = G[i-1, j]  # 上邻居
            
            elif ((112.5 <= current_theta <= 157.5) or 
                (-67.5 <= current_theta <= -22.5)):
                # 情况4：135度方向
                N1 = G[i-1, j+1]  # 右上邻居
                N2 = G[i+1, j-1]  # 左下邻居
            
            # 执行非极大值抑制
            if current_g < N1 or current_g < N2:
                suppressed_G[i, j]=0 # 抑制
            else:
                suppressed_G[i, j]=current_g

    return suppressed_G


def thresholding(G, t):
    '''Binarize G according threshold t'''
    # 正确的写法 1:
    G_binary = np.zeros_like(G, dtype=np.uint8) # 1. 创建一个全 0 数组
    G_binary[G >= t] = 255                      # 2. 只把大于 t 的设为 255
    return G_binary

from collections import deque # 用于高效实现 BFS 队列
def hysteresis_thresholding(G, low, high):
    '''Binarize G according threshold low and high'''
    # TODO: Please complete this function.
    # your code here
    # 强边缘+弱边缘
    G_low = thresholding(G, low)
    # 强边缘
    G_high = thresholding(G, high)
    # 弱边缘
    G_weak = G_low - G_high

    G_hyst = G_high.copy()

    rows, cols = G.shape

    # 获取强边缘像素坐标
    strong_pixel_r, strong_pixel_c = np.where(G_high == 255)

    # 坐标打包放入队列
    queue = deque(zip(strong_pixel_r, strong_pixel_c))

    # BFS搜索
    while queue: 

        r, c = queue.popleft()


    # 检查附近8个邻居
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                # 跳过自己本身的像素
                if dr == 0 and dc == 0:
                    continue
                # 更新索引
                nr, nc = r + dr, c + dc

            # 限制在边界内
            if 0 <= nr < rows and 0 <= nc < cols:
            # 检查邻近的边缘是弱边缘且未被处理过
                if G_weak[nr, nc] ==255 and G_hyst[nr, nc] == 0:
                    G_hyst[nr, nc] = 255
                    queue.append((nr, nc))

    return G_low, G_high, G_hyst


def hough(G_hyst):
    '''Return Hough transform of G'''
    # TODO: Please complete this function.
    # your code here    
    height, width = G_hyst.shape

    theta_step = 1
    thetas = np.deg2rad(np.arange(0, 180, theta_step)) # 角度弧度制转化

    # 图像中点到原点的最大距离——对角线
    max_rho = int(np.sqrt(height**2 + width**2))
    rho_step = 1
    rhos_range = np.arange(-max_rho, max_rho+1, rho_step) # +1 确保是max
    
    rho_offset = max_rho

    accumulator = np.zeros((len(rhos_range), len(thetas)), dtype=np.int64)

    # 遍历所有边缘点
    for y in range(height):
        for x in range(width):
            if G_hyst[y, x] == 255:
                #遍历所有θ值 计算ρ 计数投票
                for theta_idx, theta in enumerate(thetas):
                    rho = x * np.cos(theta) + y * np.sin(theta)

                    rho_idx = int(np.round(rho)) + rho_offset

                    accumulator[rho_idx, theta_idx] += 1
    
    return accumulator

def hough_show_as_img(hough_img ,gray_img, img):
    from PIL import Image, ImageDraw

    # 1. 找到 N 个峰值 (最亮的点)
    num_lines = 10 # 你想要的直线数量
    
    # np.argsort(..., axis=None) 会返回扁平化数组中值的索引
    # [-num_lines:] 表示取最后 N 个 (即最大的 N 个)
    flat_indices = np.argsort(hough_img.ravel())[-num_lines:]
    
    # np.unravel_index 将扁平化索引转换回 (row, col) 坐标
    # 这就得到了 (rho_idx, theta_idx)
    rho_indices, theta_indices = np.unravel_index(flat_indices, hough_img.shape)

    # 2. 准备转换所需的参数
    # (这些参数必须与你的 hough 函数中的定义 *完全* 一致)
    height, width = gray_img.shape # 使用原始灰度图的尺寸
    
    # 重新计算 thetas
    theta_step = 1
    thetas = np.deg2rad(np.arange(0, 180, theta_step))
    
    # 重新计算 rho 的偏移量
    max_rho = int(np.sqrt(height**2 + width**2))
    rho_offset = max_rho

    # 3. 将原始图像 (NumPy 数组) 转换回 PIL 图像以便绘制
    # 'img' 是你一开始 read_img_as_array 读入的原始 RGB 数组
    # 它可能是 np.float64, 需要转回 uint8
    if img.dtype != np.uint8:
        img_uint8 = img.astype(np.uint8)
    else:
        img_uint8 = img
    
    # 确保是 "RGB" 模式，这样可以画出彩色的线
    original_pil_img = Image.fromarray(img_uint8).convert("RGB")
    draw = ImageDraw.Draw(original_pil_img)

    # 4. 循环遍历每个峰值，转换并绘制
    print("正在绘制检测到的直线...")
    for rho_idx, theta_idx in zip(rho_indices, theta_indices):
        
        # 4a. 将索引 (rho_idx, theta_idx) 转换回 (rho, theta) 值
        rho = rho_idx - rho_offset
        theta = thetas[theta_idx]
        
        # 4b. 将 (rho, theta) 转换为两个 (x, y) 坐标点
        # 我们用 (x0, y0) 表示直线上最接近原点(0,0)的点
        x0 = rho * np.cos(theta)
        y0 = rho * np.sin(theta)
        
        # (dx, dy) 是直线的方向向量 (与 (x0, y0) 向量垂直)
        dx = -np.sin(theta)
        dy = np.cos(theta)

        # 从 (x0, y0) 出发，沿着方向向量正反两个方向各延伸一个足够长的距离
        # (例如 1000 或 2000 像素)，这样可以确保直线穿过整个图像
        x1 = int(x0 + 1500 * dx)
        y1 = int(y0 + 1500 * dy)
        x2 = int(x0 - 1500 * dx)
        y2 = int(y0 - 1500 * dy)
        
        # 4c. 绘制直线 (使用 "red" 红色，宽度为 2)
        draw.line([(x1, y1), (x2, y2)], fill="red", width=2)

    # 5. 显示并保存最终图像
    original_pil_img.show()
    original_pil_img.save('../data/2.7_detection_result.jpg.jpg')
    return original_pil_img


def gaussian_filter(img, s):
    filtered_arr = ndimage.gaussian_filter(img, sigma=s)
    return filtered_arr

if __name__ == '__main__':
    input_path = '../data/road.jpg'
    img = read_img_as_array(input_path)

    # question 6.2.1
    gray_img = rgb2gray(img)
    # show_array_as_img(gray_img)
    # save_array_as_img(gray_img, '../data/2.1_gray.jpg')

    # filter_img = gaussian_filter(gray_img, 3)
    # show_array_as_img(filter_img)

    # question 6.2.2
    G, Gx, Gy= sobel(gray_img)
    # show_array_as_img(G)
    # show_array_as_img(Gx)
    # show_array_as_img(Gy)
    # save_array_as_img(Gx, '../data/2.3_G_x.jpg')
    # save_array_as_img(Gy, '../data/2.3_G_y.jpg')
    # save_array_as_img(G, '../data/2.3_G.jpg')


    # question 6.2.3
    suppress_img = nonmax_suppress(G, Gx, Gy)
    # show_array_as_img(suppress_img)
    # save_array_as_img(suppress_img, '../data/2.4_supress.jpg')


    # question 6.2.4
    G_low, G_high, G_hyst = hysteresis_thresholding(suppress_img, 70, 140)
    # show_array_as_img(G_low)
    # show_array_as_img(G_high)
    # show_array_as_img(G_hyst)
    # save_array_as_img(G_low, '../data/2.5_edgemap_low.jpg')
    # save_array_as_img(G_high, '../data/2.5_edgemap_high.jpg')
    # save_array_as_img(G_hyst, '../data/2.5_edgemap.3_G.jpg')


    # question 6.3.1
    hough_img = hough(G_hyst)
    # show_array_as_img(hough_img)
    # save_array_as_img(hough_img, '../data/2.6_hough.jpg')

    # question 6.3.2
    hough_show_as_img(hough_img, gray_img, img)


    #show_array_as_img(img)
    #TODO: finish assignment Part II: detect edges on 'img'

    #gray=
    #save_path = './data/gray.jpg'
    #save_array_as_img(gray, save_path)
    