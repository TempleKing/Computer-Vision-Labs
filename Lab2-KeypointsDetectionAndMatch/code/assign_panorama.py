import cv2
import numpy as np
from tqdm import tqdm
from assign_sift import keypoint_match, draw_match, transform
from utils import read_video_frames, write_frames_to_video, write_and_show, destroyAllWindows, imshow

video_name = 'image/winter_day.mov'
images, fps = read_video_frames(video_name)
n_image = len(images)

# TODO: init panorama
# 2.1
h, w = images[0].shape[:2]
H, W = h*2, w*3
panorama = np.zeros([H,W,3])

h_start = (H-h)//2
w_start = W-w
panorama[h_start:h_start+h, w_start:w_start+w, :] = images[0]

trans_sum = np.zeros([H,W,3])
cnt = np.ones([H,W,1])*1e-10
panorama_list = []
for img in tqdm(images[::4], 'processing'):
    # TODO: stitch img to panorama one by one
    # 2.2 align and average

    # 裁剪成uint8
    current_panorama_for_sift = np.clip(panorama, 0, 255).astype(np.uint8)
    
    # 查找特征点和匹配 同assign_sift
    keypoints_img, keypoints_pano, matches = keypoint_match(img, current_panorama_for_sift, draw=False)
    
    MIN_MATCH_COUNT = 4
    if len(matches) < MIN_MATCH_COUNT:
        print("Warning: Not enough matches found. Skipping this frame.")
        # 跳过这一帧的所有后续处理
        continue
    else:
        keypoints_img = np.array([keypoints_img[m.queryIdx].pt for m in matches])
        keypoints_pano = np.array([keypoints_pano[m.trainIdx].pt for m in matches])


    src = img  
    src_kps, dst_kps = (keypoints_img, keypoints_pano)
    aligned_img = transform(src, src_kps, dst_kps, H, W)


    trans_sum += aligned_img
    cnt += (aligned_img != 0).any(2, keepdims=True)
    panorama = trans_sum/cnt
    panorama_list.append(panorama)
    # show
    imshow('results/2_panorama.jpg', panorama)

# The installed OpenCV library lacks the files required for encoding H.264, so it has been modified in AVI format.
write_frames_to_video('results/2.3_panorama_list.mp4', panorama_list, fps/2)

# panorama = algined.mean(0)
write_and_show('results/2.4_panorama.jpg', panorama)

destroyAllWindows()
