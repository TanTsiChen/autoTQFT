# Enumerate integral rank-3 fusion rings with both nontrivial elements self-dual and non-invertible.
# a^2 = 1 + x a + y b, ab = y a + z b, b^2 = 1 + z a + w b, assoc: 1 + x z + y w = y^2 + z^2.
# integral dims da, db >= 2.
sols = []
B = 400
for da in range(2, B):
    for db in range(da, B):
        for y in range(1, da*db//da + 1):
            # da*db = y*da + z*db
            rem = da*db - y*da
            if rem < 0: break
            if rem % db: continue
            z = rem // db
            if z < 1: continue
            xn = da*da - 1 - y*db
            if xn < 0 or xn % da: continue
            x = xn // da
            wn = db*db - 1 - z*da
            if wn < 0 or wn % db: continue
            w = wn // db
            if 1 + x*z + y*w == y*y + z*z:
                sols.append((da, db, x, y, z, w))
print("self-dual non-invertible integral rank-3 rings (da<=db<%d):" % B, sols)
