import math
import cv2
import numpy as np
import sys

def correct_gamma(src, gamma):
    return np.array(255*(src / 255) ** gamma, dtype = 'uint8') 


if len(sys.argv) < 2:
    sys.exit("Usage: python SWT.py <image>")
src = cv2.imread(sys.argv[1])

# src = correct_gamma(src,0.5)



# edge = cv2.Canny(src, 175, 320, apertureSize=3)
# dx = cv2.Sobel(edge,cv2.CV_64F,1,0,ksize=3)
# dy = cv2.Sobel(edge,cv2.CV_64F,0,1,ksize=3)

# theta = np.arctan2(dy, dx)

# swt = np.empty(theta.shape)
# swt[:] = np.Infinity
# rays = []

# # Magnitude of the gradients
# grad = np.sqrt(dx * dx + dy * dy)


# # Normalized directional vectors
# non_zero = grad != 0    # Get non-zero indices to prevent div by 0 error

# n_x = np.zeros_like(grad)
# n_x[non_zero] = dx[non_zero]/grad[non_zero]

# n_y = np.zeros_like(grad)
# n_y[non_zero] = dy[non_zero]/grad[non_zero]

# # TODO remember, images are stored as [y, x]
# print(np.shape(n_x))

# rays = []
# for x in range(edge.shape[1]):
#     for y in range(edge.shape[0]):
#         if edge[y,x] > 0 and grad[y,x] > 0: #FIXME Shouldn't need grad here, but error where an edge is found w/ 0 magnitude?
#             x_step = math.cos(theta[y,x]) #n_x[y, x]
#             y_step = math.sin(theta[y,x]) #n_y[y, x]

#             ray = []
#             ray.append((x,y))
#             prev_x, prev_y, n = x, y, 0

#             while True:
#                 n +=1

#                 next_x = math.floor(x + x_step * n)
#                 next_y = math.floor(y + y_step * n)

#                 if next_x != prev_x or next_y != prev_y:

#                     try:
#                         if edge[next_y, next_x] > 0:
#                             # Found end of ray
#                             ray.append((next_x, next_y))    

#                             # print(-theta[y,x] - np.pi / 6, theta[next_y, next_x], -theta[y,x] + np.pi / 6, theta[y,x], np.pi / 6)

#                             # dot = (n_x[y,x] * n_x[next_y, next_x] + n_y[y,x] * n_y[next_y, next_x]) / (grad[y,x] * grad[next_y, next_x])

#                             # if math.acos(dot) <= np.pi / 2:
#                             # thickness = math.sqrt( (next_x - x) * (next_x - x) + (next_y - y) * (next_y - y) )
#                             for (rp_x, rp_y) in ray:
#                             #     swt[rp_y, rp_x] = min(thickness, swt[rp_y, rp_x])
#                                 swt[rp_y, rp_x] = 200

#                             rays.append(ray)
#                             break
#                             # if theta[next_y, next_x] <= 


                        
#                         ray.append((next_x, next_y))
#                     except IndexError:  # Reached image border without finding another edge
#                         break

#                     prev_x = next_x
#                     prev_y = next_y

#     print(x,y)
                



            
        
    

# cv2.imshow('edge', cv2.resize(edge, (int(len(src[0]) / 1), int(len(src) / 1))) )

# cv2.imshow('grad', cv2.resize(grad, (int(len(src[0]) / 1), int(len(src) / 1))) )

# cv2.imshow('swt', cv2.resize(swt, (int(len(src[0]) / 1), int(len(src) / 1))) )

rects, draw, chainBBs   = cv2.text.detectTextSWT(src, True)
for rect in rects:
    cv2.rectangle(src, rect, (255,0,0), 2)
cv2.imshow("img", cv2.resize(src, (int(len(src[0]) / 1), int(len(src) / 1))) )


cv2.waitKey()


# img = cv2.imread('16017999024332957.jpg')

# cv2.imshow("image", draw)
# cv2.waitKey(0)
# cv2.destroyAllWindows()