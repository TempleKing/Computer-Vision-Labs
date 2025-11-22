import cv2
# from os import path
import os
import numpy as np
from tqdm import tqdm
from assign_sift import draw_match, transform
from utils import (
    imshow, imread,
    write_and_show, destroyAllWindows,
    read_video_frames, write_frames_to_video
)

def orb_keypoint_match(img1, img2, max_n_match=100, draw=True):
    # make sure they are of dtype uint8
    img1 = np.uint8(img1)
    img2 = np.uint8(img2)

    # TODO: convert to grayscale by `cv2.cvtColor`
    img1_gray = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    img2_gray = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)


    # TODO: detect keypoints and generate descriptor by by 'orb.detectAndCompute', modify parameters for cv2.ORB_create for more stable results.
    orb = cv2.ORB_create(
        nfeatures=2000,
        scaleFactor=1.2,
        nlevels=8,
        edgeThreshold=31,
        firstLevel=0,
        WTA_K=2,
        scoreType=cv2.ORB_HARRIS_SCORE,
        patchSize=31)
        
    
    keypoints1, descriptors1 = orb.detectAndCompute(img1_gray, mask=None)
    keypoints2, descriptors2 = orb.detectAndCompute(img2_gray, mask=None)


    # TODO: convert descriptors1, descriptors2 to np.float32
    # descriptors1 = np.float32(descriptors1)
    # descriptors2 = np.float32(descriptors2)

    # TODO: Knn match and Lowe's ratio test
    # LSH索引创建FLANN匹配器
    FLANN_INDEX_LSH = 6
    index_params = dict(algorithm=FLANN_INDEX_LSH,
                        table_number=6,
                        key_size=12,
                        multi_probe_level=1)
    search_params = dict(checks=50)


    matcher = cv2.FlannBasedMatcher(index_params, search_params)
    best_2 = matcher.knnMatch(
                queryDescriptors = descriptors1,
                trainDescriptors = descriptors2,
                k = 2)

    # TODO: select best `max_n_match` matches
    ratio = 0.7
    match = []
    for m,n in best_2:
        if m.distance < ratio*n.distance:
            match.append(m)

    # match = sorted(match, key = lambda x:x.distance)
    # match = match[:100]
    return keypoints1, keypoints2, match


if __name__ == '__main__':
    # read in video
    video_name = 'image/rain2.mov'
    images, fps = read_video_frames(video_name)
    images = np.asarray(images)

    # get stabilized frames
    stabilized = []
    reference = images[0] # 视频的第一帧作为参考
    H, W = reference.shape[:2]

    stabilized.append(reference)
    MIN_MATCH_COUNT = 10

    for img in tqdm(images[2::2], 'processing'):
        ## TODO find keypoints and matches between each input img and the reference image
        img_kps, ref_kps, match = orb_keypoint_match(img, reference)

        # TODO: align all frames to reference frame (images[0])
        trans = np.zeros_like(reference)

        if len(match) >= MIN_MATCH_COUNT:
            src_pts = np.float32([ img_kps[m.queryIdx].pt for m in match ]).reshape(-1, 1, 2)
            dst_pts = np.float32([ ref_kps[m.trainIdx].pt for m in match ]).reshape(-1, 1, 2)
            M, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)

            if M is not None:
                # 使用 M 将 'img' 扭曲(warp)到 'reference' 的坐标系
                trans = cv2.warpPerspective(img, M, (W, H))
            else:
                print('findHomography failed, skip')

        else:
            print(f"Warning: Insufficient matching points ({len(match)}/{MIN_MATCH_COUNT}),skip")

        stabilized.append(trans)
        imshow('trans.jpg', trans)

    # write stabilized frames to a video
    write_frames_to_video('results/3.2_stabilized.mp4', stabilized, fps/2)

    # get rain free images
    stabilized_mean = np.mean(stabilized, 0)
    write_and_show('results/3.3_stabilized_mean.jpg', stabilized_mean)

    destroyAllWindows()
