"""
QMC2 (mflac/mgg) 解密 - 从 unlock-music 算法移植
"""
import struct
from pathlib import Path

OGG_HEADER = bytes([0x4F, 0x67, 0x67, 0x53])
FLAC_HEADER = bytes([0x66, 0x4C, 0x61, 0x43])

QMOggPublicHeader1 = bytes([
    0x4f, 0x67, 0x67, 0x53, 0x00, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xff, 0xff,
    0xff, 0xff, 0x00, 0x00, 0x00, 0x00, 0xff, 0xff, 0xff, 0xff, 0x01, 0x1e, 0x01, 0x76, 0x6f, 0x72,
    0x62, 0x69, 0x73, 0x00, 0x00, 0x00, 0x00, 0x02, 0x44, 0xac, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0xee, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00, 0xb8, 0x01, 0x4f, 0x67, 0x67, 0x53, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xff, 0xff, 0xff, 0xff, 0x01, 0x00, 0x00, 0x00,
    0xff, 0xff, 0xff, 0xff
])

QMOggPublicHeader2 = bytes([
    0x03, 0x76, 0x6f, 0x72, 0x62, 0x69, 0x73, 0x2c, 0x00, 0x00, 0x00, 0x58, 0x69, 0x70, 0x68, 0x2e,
    0x4f, 0x72, 0x67, 0x20, 0x6c, 0x69, 0x62, 0x56, 0x6f, 0x72, 0x62, 0x69, 0x73, 0x20, 0x49, 0x20,
    0x32, 0x30, 0x31, 0x35, 0x30, 0x31, 0x30, 0x35, 0x20, 0x28, 0xe2, 0x9b, 0x84, 0xe2, 0x9b, 0x84,
    0xe2, 0x9b, 0x84, 0xe2, 0x9b, 0x84, 0x29, 0xff, 0x00, 0x00, 0x00, 0xff, 0x00, 0x00, 0x00, 0x54,
    0x49, 0x54, 0x4c, 0x45, 0x3d
])

QMOggPublicConf1 = [
    9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 0, 0,
    0, 0, 9, 9, 9, 9, 0, 0, 0, 0, 9, 9, 9, 9, 9, 9,
    9, 9, 9, 9, 9, 9, 9, 6, 3, 3, 3, 3, 6, 6, 6, 6,
    3, 3, 3, 3, 6, 6, 6, 6, 6, 9, 9, 9, 9, 9, 9, 9,
    9, 9, 9, 9, 9, 9, 9, 9, 0, 0, 0, 0, 9, 9, 9, 9,
    0, 0, 0, 0
]

QMOggPublicConf2 = [
    3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
    3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
    3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
    3, 3, 3, 3, 3, 3, 3, 0, 1, 3, 3, 0, 1, 3, 3, 3,
    3, 3, 3, 3, 3
]

QMCDefaultMaskMatrix = bytes([
    0xde, 0x51, 0xfa, 0xc3, 0x4a, 0xd6, 0xca, 0x90,
    0x7e, 0x67, 0x5e, 0xf7, 0xd5, 0x52, 0x84, 0xd8,
    0x47, 0x95, 0xbb, 0xa1, 0xaa, 0xc6, 0x66, 0x23,
    0x92, 0x62, 0xf3, 0x74, 0xa1, 0x9f, 0xf4, 0xa0,
    0x1d, 0x3f, 0x5b, 0xf0, 0x13, 0x0e, 0x09, 0x3d,
    0xf9, 0xbc, 0x00, 0x11
])

# 预计算 AllMapping 和 Mask128to44（只保留非空槽位，跟 TS 的 forEach 行为一致）
AllMapping = {}
for i in range(128):
    realIdx = (i * i + 27) % 256
    if realIdx in AllMapping:
        AllMapping[realIdx].append(i)
    else:
        AllMapping[realIdx] = [i]

Mask128to44 = [0] * 128
idx44 = 0
for all128 in AllMapping.values():
    for _i128 in all128:
        Mask128to44[_i128] = idx44
    idx44 += 1


class QmcMask:
    def __init__(self, matrix):
        if isinstance(matrix, bytes):
            matrix = list(matrix)
        if len(matrix) == 44:
            self.Matrix128 = self._generate128(matrix)
        elif len(matrix) == 128:
            self.Matrix128 = list(matrix)
        else:
            raise ValueError(f"invalid mask length: {len(matrix)}")

    def _generate128(self, matrix44):
        matrix128 = [0] * 128
        idx44 = 0
        for it256 in AllMapping.values():
            for m in it256:
                matrix128[m] = matrix44[idx44]
            idx44 += 1
        return matrix128

    def decrypt(self, data):
        dst = bytearray(data)
        index = -1
        maskIdx = -1
        for cur in range(len(data)):
            index += 1
            maskIdx += 1
            if index == 0x8000 or (index > 0x8000 and (index + 1) % 0x8000 == 0):
                index += 1
                maskIdx += 1
            if maskIdx >= 128:
                maskIdx -= 128
            dst[cur] ^= self.Matrix128[maskIdx]
        return bytes(dst)


def bytes_has_prefix(data, prefix):
    if len(prefix) > len(data):
        return False
    return all(data[i] == prefix[i] for i in range(len(prefix)))


def qmc_mask_detect_mgg(data):
    if len(data) < 0x100:
        return None

    matrixConfidence = [{} for _ in range(44)]

    page2 = data[0x54] ^ data[0x0C] ^ QMOggPublicHeader1[0x0C]
    spHeader = qmc_generate_ogg_header(page2)
    spConf = qmc_generate_ogg_conf(page2)

    for idx128 in range(len(spHeader)):
        if spConf[idx128] == 0:
            continue
        idx44 = Mask128to44[idx128 % 128]
        _m = data[idx128] ^ spHeader[idx128]
        confidence = spConf[idx128]
        if _m in matrixConfidence[idx44]:
            matrixConfidence[idx44][_m] += confidence
        else:
            matrixConfidence[idx44][_m] = confidence

    matrix = []
    try:
        for i in range(44):
            matrix.append(calc_mask_from_confidence(matrixConfidence[i]))
    except Exception:
        return None

    mask = QmcMask(matrix)
    if not bytes_has_prefix(mask.decrypt(data[:len(OGG_HEADER)]), OGG_HEADER):
        return None
    return mask


def calc_mask_from_confidence(confidence):
    if not confidence:
        raise ValueError("can not match at least one key")
    result = 0
    conf = -1
    for idx, c in confidence.items():
        if c > conf:
            result = idx
            conf = c
    return result


def qmc_generate_ogg_header(page2):
    spec = [page2, 0xFF]
    for i in range(2, page2):
        spec.append(0xFF)
    spec.append(0xFF)
    return bytes(list(QMOggPublicHeader1) + spec + list(QMOggPublicHeader2))


def qmc_generate_ogg_conf(page2):
    specConf = [6, 0]
    for i in range(2, page2):
        specConf.append(4)
    specConf.append(0)
    return QMOggPublicConf1 + specConf + QMOggPublicConf2


def decrypt_mgg(input_path, output_path):
    data = input_path.read_bytes()

    # 从文件尾部提取 key
    keyLen = struct.unpack('<I', data[-4:])[0]
    keyPos = len(data) - 4 - keyLen
    audioData = data[:keyPos]
    keyData = data[keyPos:keyPos + keyLen]

    # 尝试检测 mask
    mask = qmc_mask_detect_mgg(audioData)

    if mask is None and keyData:
        # 尝试用 keyData 作为 mask（base64 解码后的 44 字节）
        import base64
        try:
            decoded = base64.b64decode(keyData)
            if len(decoded) == 44:
                mask = QmcMask(decoded)
        except Exception:
            pass

    if mask is None:
        raise ValueError("无法检测解密 mask，此格式可能需要联网查询 key")

    decrypted = mask.decrypt(audioData)
    output_path.write_bytes(decrypted)
    return output_path


if __name__ == '__main__':
    import sys
    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2]) if len(sys.argv) > 2 else input_file.with_suffix('.ogg')
    decrypt_mgg(input_file, output_file)
    print(f"解密完成: {output_file}")
