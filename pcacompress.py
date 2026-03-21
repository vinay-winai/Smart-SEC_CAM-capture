from cv2 import cv2
import numpy as np
import imageio
from PIL import Image
from paths import FRAMES_DIR, FINAL_OP_DIR

# IMPORTING IMAGE USING SCIPY AND TAKING R,G,B COMPONENTS
def _resolve_numpc(p, numpc=None, ratio=0.25):
        if numpc is None:
                numpc = int(p * ratio)
        numpc = max(1, min(p, int(numpc)))
        return numpc


def comp_2d(image_2d, numpc=None, ratio=0.25):  # FUNCTION FOR RECONSTRUCTING 2D MATRIX USING PCA
                mean_vec = np.mean(image_2d, axis=1, keepdims=True)
                cov_mat = image_2d - mean_vec
                eig_val, eig_vec = np.linalg.eigh(np.cov(cov_mat))  # USING "eigh", SO THAT PROPRTIES OF HERMITIAN MATRIX CAN BE USED
                p = np.size(eig_vec, axis=1)
                idx = np.argsort(eig_val)[::-1]
                eig_vec = eig_vec[:, idx]
                numpc = _resolve_numpc(p, numpc=numpc, ratio=ratio)
                eig_vec = eig_vec[:, :numpc]
                score = np.dot(eig_vec.T, cov_mat)
                recon = np.dot(eig_vec, score) + mean_vec
                recon_img_mat = np.clip(recon, 0, 255).astype(np.uint8)
                return recon_img_mat


def compress2(a, numpc=None, ratio=0.25):
        a_np = np.array(a)
        a_r = a_np[:,:,0]
        a_g = a_np[:,:,1]
        a_b = a_np[:,:,2]
        a_r_recon = comp_2d(a_r, numpc=numpc, ratio=ratio)
        a_g_recon = comp_2d(a_g, numpc=numpc, ratio=ratio)
        a_b_recon = comp_2d(a_b, numpc=numpc, ratio=ratio)
        recon_color_img = np.dstack((a_r_recon, a_g_recon, a_b_recon)) # COMBINING R.G,B COMPONENTS TO PRODUCE COLOR IMAGE
        recon_color_img = Image.fromarray(recon_color_img)
        return recon_color_img


def compression_from_frames(frames, resize_to=(600, 600), numpc=None, ratio=0.25):
    output = []
    for frame in frames:
        resized = cv2.resize(frame, resize_to)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        compressed = compress2(rgb, numpc=numpc, ratio=ratio)
        output.append(cv2.cvtColor(np.array(compressed), cv2.COLOR_RGB2BGR))
    return output


def compression1(numpc=None, ratio=0.25):
    nf = len(list(FRAMES_DIR.glob("*.jpg")))
    for i in range(1, nf+1):
        a = imageio.imread(FRAMES_DIR / f"{i}.jpg")
        b = compress2(a, numpc=numpc, ratio=ratio)
        imageio.imwrite(FINAL_OP_DIR / f"{i}.jpg", b, format=None)
        

# def deleteFrames():
#     files = glob.glob('D:\\python_idleprog\\Practice\\frames\\*.jpg')
#     for f in files:
#         os.remove(f)


