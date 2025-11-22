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
    G_binary = np.zeros_like(G, dtype=np.uint8) # 1. 创建一个全 0 数组
    G_binary[G >= t] = 255                      # 2. 只把大于 t 的设为 255
    return G_binary


from collections import deque # 用于高效实现 BFS 队列
def hysteresis_thresholding(G, low, high):
    '''Binarize G according threshold low and high'''
    # TODO: Please complete this function.
    # your code here
    # 强边缘+若边缘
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
            try:
                r, c = queue.popleft()
            except IndexError:
                break # 队列已空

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


def hough(G_hyst, rho_step, theta_step):
    '''Return Hough transform of G with specified resolution.'''
    height, width = G_hyst.shape

    # 1. Theta setup
    thetas = np.deg2rad(np.arange(0, 180, theta_step))
    
    # 2. Rho setup
    max_rho = int(np.sqrt(height**2 + width**2))
    
    # (rho_step=5, max_rho=100) -> 20 bins per side + 1 center
    # 我们需要知道 rho=0 对应的索引，所以我们计算每半边的 bin 数量
    rho_bins_per_side = int(np.ceil(max_rho / rho_step))
    
    # 总的 rho bin 数量 = 
    rho_bins_count = 2 * rho_bins_per_side + 1
    
    # rho = 0 对应的索引就是中心的那个 bin
    rho_offset_idx = rho_bins_per_side 
    
    accumulator = np.zeros((rho_bins_count, len(thetas)), dtype=np.int64)

    # 3. 遍历所有边缘点
    for y in range(height):
        for x in range(width):
            if G_hyst[y, x] == 255:
                # 遍历所有θ值
                for theta_idx, theta in enumerate(thetas):
                    rho = x * np.cos(theta) + y * np.sin(theta)

                    # *** 关键修正 ***
                    # 根据 rho_step 计算 rho 索引
                    # rho_val / rho_step 得到它属于第几个 bin
                    # 再加上偏移量，使其 centered at rho_offset_idx
                    rho_idx = int(np.round(rho / rho_step)) + rho_offset_idx

                    # 确保索引在边界内
                    if 0 <= rho_idx < rho_bins_count:
                        accumulator[rho_idx, theta_idx] += 1
    
    # 返回累加器 和 反向计算所需的参数
    return accumulator, thetas, rho_step, rho_offset_idx

# (确保在文件顶部 import numpy as np)
def hough_show_as_img(hough_img, gray_img, original_rgb_img, 
                      thetas, rho_step, rho_offset_idx, save_path):
    
    from PIL import Image, ImageDraw
    
    num_lines = 10 
    flat_indices = np.argsort(hough_img.ravel())[-num_lines:]
    rho_indices, theta_indices = np.unravel_index(flat_indices, hough_img.shape)

    # 准备转换所需的参数 (现在它们是参数了)
    # height, width = gray_img.shape
    # ...
    
    # 转换回 PIL 图像
    if original_rgb_img.dtype != np.uint8:
        img_uint8 = original_rgb_img.astype(np.uint8)
    else:
        img_uint8 = original_rgb_img
    
    original_pil_img = Image.fromarray(img_uint8).convert("RGB")
    draw = ImageDraw.Draw(original_pil_img)

    print(f"正在绘制直线并保存到 {save_path}...")
    for rho_idx, theta_idx in zip(rho_indices, theta_indices):
        
        # *** 关键修正 ***
        # 4a. 将索引 (rho_idx, theta_idx) 转换回 (rho, theta) 值
        
        # 反向计算: (idx - offset) * step
        rho = (rho_idx - rho_offset_idx) * rho_step 
        theta = thetas[theta_idx]
        
        # 4b. (这部分和之前一样)
        x0 = rho * np.cos(theta)
        y0 = rho * np.sin(theta)
        dx = -np.sin(theta)
        dy = np.cos(theta)
        x1 = int(x0 + 1500 * dx)
        y1 = int(y0 + 1500 * dy)
        x2 = int(x0 - 1500 * dx)
        y2 = int(y0 - 1500 * dy)
        
        draw.line([(x1, y1), (x2, y2)], fill="red", width=2)

    # 5. 显示并保存最终图像
    original_pil_img.show()
    original_pil_img.save(save_path)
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

    # filter_img = gaussian_filter(img, 0.5)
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
    G_low, G_high, G_hyst = hysteresis_thresholding(suppress_img, 70, 200)
    # show_array_as_img(G_low)
    # show_array_as_img(G_high)
    # show_array_as_img(G_hyst)
    # save_array_as_img(G_low, '../data/2.5_edgemap_low.jpg')
    # save_array_as_img(G_high, '../data/2.5_edgemap_high.jpg')
    # save_array_as_img(G_hyst, '../data/2.5_edgemap.3_G.jpg')


    # question 6.3.1
    # hough_img = hough(G_hyst)
    # show_array_as_img(hough_img)
    # save_array_as_img(hough_img, '../data/2.6_hough.jpg')

    # question 6.3.2
    # hough_show_as_img(hough_img, gray_img, img)

    # question 6.3.3
    if __name__ == '__main__':
    # 导入 time 模块

        import time
        
        input_path = '../data/road.jpg'
        img = read_img_as_array(input_path)
        

        # --- 1. 低分辨率测试 ---
        print("\n--- 正在运行低分辨率测试 ---")
        rho_step_low = 10.0
        theta_step_low = 10.0 # 每 5 度一个 bin

        start_time_low = time.time()
        hough_img_low, thetas_low, rho_step_low, rho_offset_low = hough(G_hyst, rho_step_low, theta_step_low)
        end_time_low = time.time()
        
        print(f"低分辨率霍夫变换耗时: {end_time_low - start_time_low:.4f} 秒")
        print(f"低分辨率累加器形状: {hough_img_low.shape}")

        hough_show_as_img(hough_img_low, gray_img, img, 
                        thetas_low, rho_step_low, rho_offset_low, 
                        save_path='../data/2.8_detection_result_low_resolution.jpg')


        # --- 2. 高分辨率测试 ---
        print("\n--- 正在运行高分辨率测试 ---")
        rho_step_high = 0.5
        theta_step_high = 0.5 # 每 0.5 度一个 bin

        start_time_high = time.time()
        hough_img_high, thetas_high, rho_step_high, rho_offset_high = hough(G_hyst, rho_step_high, theta_step_high)
        end_time_high = time.time()

        print(f"高分辨率霍夫变换耗时: {end_time_high - start_time_high:.4f} 秒")
        print(f"高分辨率累加器形状: {hough_img_high.shape}")

        hough_show_as_img(hough_img_high, gray_img, img, 
                        thetas_high, rho_step_high, rho_offset_high, 
                        save_path='../data/2.8_detection_result_high_resolution.jpg')


    #show_array_as_img(img)
    #TODO: finish assignment Part II: detect edges on 'img'

    #gray=
    #save_path = './data/gray.jpg'
    #save_array_as_img(gray, save_path)
    