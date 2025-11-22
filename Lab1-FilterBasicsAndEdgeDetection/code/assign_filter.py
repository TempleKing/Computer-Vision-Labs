from PIL import Image # pillow package
import numpy as np
from scipy import ndimage

def read_img_as_array(file):
    '''read image and convert it to numpy array with dtype np.float64'''
    img = Image.open(file)
    arr = np.asarray(img, dtype=np.float64)
    return arr

def save_array_as_img(arr, file):
    min, max = arr.min(), arr.max()
    if min < 0 or max > 255:  # make sure arr falls in [0,255]
        arr = (arr - min)/(max-min)*255

    arr = arr.astype(np.uint8)
    img = Image.fromarray(arr)
    img.save(file)

def show_array_as_img(arr, rescale='minmax'):
    
    # make sure arr falls in [0,255]
    min, max = arr.min(), arr.max()
    if min < 0 or max > 255:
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
def gaussian_filter(img, s):
    '''Perform gaussian filter of size 3 x 3 to image 'arr', and return the filtered image.'''
    # TODO: Please complete this function.
    # your code here
    gauss = np.array([[1, 2, 1],
                      [2, 4, 2],
                      [1, 2, 1]])
    gauss = gauss/gauss.sum()

    # solution1 turned into gray
    # img = rgb2gray(img)
    # filtered_arr  = ndimage.convolve(img, gauss)

    # solution2 keep 3 dims
    # 数据类型转换
    original_img_float = img.astype(np.float32)
    # 创建输出数组 与原始大小一致
    filtered_arr = np.zeros_like(original_img_float, dtype=np.float32)
    # 获取通道数
    num_channels = original_img_float.shape[-1]
    for i in range(num_channels):
        filtered_arr[:, :, i] = ndimage.convolve(original_img_float[:, :, i], gauss)
    return filtered_arr 


def sharpen(img, sigma, alpha):
    '''Sharpen the image. 'sigma' is the standard deviation of Gaussian filter. 'alpha' controls how much details to add.'''
    # TODO: Please complete this function.
    # your code here
    original_img_float = img.astype(np.float32)
    blurred = gaussian_filter(original_img_float, sigma)
    detailed = img - blurred
    arr = img + alpha * detailed
    return arr

def median_filter(img, s):
    '''Perform median filter of size s x s to image 'arr', and return the filtered image.'''
    # TODO: Please complete this function.
    # your code here
    original_img = img.astype(np.uint8)
    H, W, C =original_img.shape
    filtered_arr = np.zeros_like(original_img, dtype=np.uint8)
    
    padding_size = 1
    padding_img = np.pad(img,
                         ((padding_size, padding_size),#上下各添加1行
                          (padding_size, padding_size),#左右各添加1行
                          (0,0)),#通道维度不填充
                          mode = 'edge')
    
    for i in range(H):
        for j in range(W):
            for c in range(C):
                neighborhood = padding_img[i:i+3, j:j+3, c]
                flattened = neighborhood.flatten()
                median_value = np.median(flattened)
                filtered_arr[i, j, c] = median_value
    
    return filtered_arr


if __name__ == '__main__':
    input_path = '../data/library.jpg'
    img = read_img_as_array(input_path)
    # Question1
    blur_1 = gaussian_filter(img, [3,3,0])
    blur_1 = np.clip(blur_1, 0, 255).astype(np.uint8)
    show_array_as_img(blur_1)
    save_array_as_img(blur_1, '../data/1.1_blur.jpg')

    # # Question2
    sharp = sharpen(img, [3,3,0], 3)
    show_array_as_img(sharp)
    save_array_as_img(sharp, '../data/1.2_sharpened.jpg')

    # Question3
    #median
    # input_path = '../data/tower.jpg'
    # img = read_img_as_array(input_path)
    # med_blur = median_filter(img, 3)
    # show_array_as_img(med_blur)
    # save_array_as_img(med_blur, '../data/1.3_denoised_median.jpg')

    #Gaussian
    # input_path = '../data/tower.jpg'
    # img = read_img_as_array(input_path)
    # blur_1 = gaussian_filter(img, [3,3,0])
    # blur_1 = np.clip(blur_1, 0, 255).astype(np.uint8)
    # show_array_as_img(blur_1)
    # save_array_as_img(blur_1, '../data/1.3_denoised_gaussian.jpg')

    #TODO: finish assignment Part I.
