"""
小红书签名获取模块

通过 Playwright JS 注入获取请求签名参数 (X-S, X-T, X-S-Common)
完全对齐 MediaCrawler 项目实现 - 使用自定义 Base64 编码和 CRC32
"""

import asyncio
import ctypes
import hashlib
import json
import logging
import time
import random
from typing import Dict, Optional, Any
from urllib.parse import quote

logger = logging.getLogger(__name__)


# 小红书自定义 Base64 字符表（打乱顺序用于混淆）
BASE64_CHARS = list("ZmserbBoHQtNP+wOcza/LpngG8yJq42KWYj0DSfdikx3VT16IlUAFM97hECvuRX5")

# CRC32 查找表
CRC32_TABLE = [
    0, 1996959894, 3993919788, 2567524794, 124634137, 1886057615, 3915621685,
    2657392035, 249268274, 2044508324, 3772115230, 2547177864, 162941995,
    2125561021, 3887607047, 2428444049, 498536548, 1789927666, 4089016648,
    2227061214, 450548861, 1843258603, 4107580753, 2211677639, 325883990,
    1684777152, 4251122042, 2321926636, 335633487, 1661365465, 4195302755,
    2366115317, 997073096, 1281953886, 3579855332, 2724688242, 1006888145,
    1258607687, 3524101629, 2768942443, 901097722, 1119000684, 3686517206,
    2898065728, 853044451, 1172266101, 3705015759, 2882616665, 651767980,
    1373503546, 3369554304, 3218104598, 565507253, 1454621731, 3485111705,
    3099436303, 671266974, 1594198024, 3322730930, 2970347812, 795835527,
    1483230225, 3244367275, 3060149565, 1994146192, 31158534, 2563907772,
    4023717930, 1907459465, 112637215, 2680153253, 3904427059, 2013776290,
    251722036, 2517215374, 3775830040, 2137656763, 141376813, 2439277719,
    3865271297, 1802195444, 476864866, 2238001368, 4066508878, 1812370925,
    453092731, 2181625025, 4111451223, 1706088902, 314042704, 2344532202,
    4240017532, 1658658271, 366619977, 2362670323, 4224994405, 1303535960,
    984961486, 2747007092, 3569037538, 1256170817, 1037604311, 2765210733,
    3554079995, 1131014506, 879679996, 2909243462, 3663771856, 1141124467,
    855842277, 2852801631, 3708648649, 1342533948, 654459306, 3188396048,
    3373015174, 1466479909, 544179635, 3110523913, 3462522015, 1591671054,
    702138776, 2966460450, 3352799412, 1504918807, 783551873, 3082640443,
    3233442989, 3988292384, 2596254646, 62317068, 1957810842, 3939845945,
    2647816111, 81470997, 1943803523, 3814918930, 2489596804, 225274430,
    2053790376, 3826175755, 2466906013, 167816743, 2097651377, 4027552580,
    2265490386, 503444072, 1762050814, 4150417245, 2154129355, 426522225,
    1852507879, 4275313526, 2312317920, 282753626, 1742555852, 4189708143,
    2394877945, 397917763, 1622183637, 3604390888, 2714866558, 953729732,
    1340076626, 3518719985, 2797360999, 1068828381, 1219638859, 3624741850,
    2936675148, 906185462, 1090812512, 3747672003, 2825379669, 829329135,
    1181335161, 3412177804, 3160834842, 628085408, 1382605366, 3423369109,
    3138078467, 570562233, 1426400815, 3317316542, 2998733608, 733239954,
    1555261956, 3268935591, 3050360625, 752459403, 1541320221, 2607071920,
    3965973030, 1969922972, 40735498, 2617837225, 3943577151, 1913087877,
    83908371, 2512341634, 3803740692, 2075208622, 213261112, 2463272603,
    3855990285, 2094854071, 198958881, 2262029012, 4057260610, 1759359992,
    534414190, 2176718541, 4139329115, 1873836001, 414664567, 2282248934,
    4279200368, 1711684554, 285281116, 2405801727, 4167216745, 1634467795,
    376229701, 2685067896, 3608007406, 1308918612, 956543938, 2808555105,
    3495958263, 1231636301, 1047427035, 2932959818, 3654703836, 1088359270,
    936918000, 2847714899, 3736837829, 1202900863, 817233897, 3183342108,
    3401237130, 1404277552, 615818150, 3134207493, 3453421203, 1423857449,
    601450431, 3009837614, 3294710456, 1567103746, 711928724, 3020668471,
    3272380065, 1510334235, 755167117,
]


def _right_shift_unsigned(num: int, bit: int = 0) -> int:
    """Python 实现 JavaScript 无符号右移 (>>>)"""
    val = ctypes.c_uint32(num).value >> bit
    MAX32INT = 4294967295
    return (val + (MAX32INT + 1)) % (2 * (MAX32INT + 1)) - MAX32INT - 1


def mrc(e: str) -> int:
    """CRC32 变体，用于 x-s-common 中的 x9 字段"""
    o = -1
    for n in range(min(57, len(e))):
        o = CRC32_TABLE[(o & 255) ^ ord(e[n])] ^ _right_shift_unsigned(o, 8)
    return o ^ -1 ^ 3988292384


def _triplet_to_base64(e: int) -> str:
    """将 24 位整数转换为 4 个 Base64 字符"""
    return (
        BASE64_CHARS[(e >> 18) & 63]
        + BASE64_CHARS[(e >> 12) & 63]
        + BASE64_CHARS[(e >> 6) & 63]
        + BASE64_CHARS[e & 63]
    )


def _encode_chunk(data: list, start: int, end: int) -> str:
    """编码数据块"""
    result = []
    for i in range(start, end, 3):
        c = ((data[i] << 16) & 0xFF0000) + ((data[i + 1] << 8) & 0xFF00) + (data[i + 2] & 0xFF)
        result.append(_triplet_to_base64(c))
    return "".join(result)


def encode_utf8(s: str) -> list:
    """将字符串编码为 UTF-8 字节列表"""
    encoded = quote(s, safe="~()*!.'")
    result = []
    i = 0
    while i < len(encoded):
        if encoded[i] == "%":
            result.append(int(encoded[i + 1: i + 3], 16))
            i += 3
        else:
            result.append(ord(encoded[i]))
            i += 1
    return result


def b64_encode(data: list) -> str:
    """自定义 Base64 编码（使用小红书打乱的字符表）"""
    length = len(data)
    remainder = length % 3
    chunks = []

    main_length = length - remainder
    for i in range(0, main_length, 16383):
        chunks.append(_encode_chunk(data, i, min(i + 16383, main_length)))

    if remainder == 1:
        a = data[length - 1]
        chunks.append(BASE64_CHARS[a >> 2] + BASE64_CHARS[(a << 4) & 63] + "==")
    elif remainder == 2:
        a = (data[length - 2] << 8) + data[length - 1]
        chunks.append(
            BASE64_CHARS[a >> 10] + BASE64_CHARS[(a >> 4) & 63] + BASE64_CHARS[(a << 2) & 63] + "="
        )

    return "".join(chunks)


def get_trace_id() -> str:
    """生成 trace ID"""
    return "".join(random.choice("abcdef0123456789") for _ in range(16))


def _md5_hex(s: str) -> str:
    """计算 MD5 哈希值"""
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def _build_sign_string(uri: str, data: Optional[Dict] = None, method: str = "POST") -> str:
    """构建待签名字符串"""
    if method.upper() == "POST":
        c = uri
        if data is not None:
            if isinstance(data, dict):
                c += json.dumps(data, separators=(",", ":"), ensure_ascii=False)
            elif isinstance(data, str):
                c += data
        return c
    else:
        # GET 请求
        if not data or (isinstance(data, dict) and len(data) == 0):
            return uri
        if isinstance(data, dict):
            params = []
            for key in data.keys():
                value = data[key]
                if isinstance(value, list):
                    value_str = ",".join(str(v) for v in value)
                elif value is not None:
                    value_str = str(value)
                else:
                    value_str = ""
                params.append(f"{key}={value_str}")
            return f"{uri}?{'&'.join(params)}"
        elif isinstance(data, str):
            return f"{uri}?{data}"
        return uri


def _build_xs_payload(x3_value: str, data_type: str = "object") -> str:
    """构建 x-s 签名"""
    s = {
        "x0": "4.2.1",
        "x1": "xhs-pc-web",
        "x2": "Windows",
        "x3": x3_value,
        "x4": data_type,
    }
    return "XYS_" + b64_encode(encode_utf8(json.dumps(s, separators=(",", ":"))))


def _build_xs_common(a1: str, b1: str, x_s: str, x_t: str) -> str:
    """构建 x-s-common 请求头"""
    payload = {
        "s0": 3,
        "s1": "",
        "x0": "1",
        "x1": "4.2.2",
        "x2": "Windows",
        "x3": "xhs-pc-web",
        "x4": "4.74.0",
        "x5": a1,
        "x6": x_t,
        "x7": x_s,
        "x8": b1,
        "x9": mrc(x_t + x_s + b1),
        "x10": 154,
        "x11": "normal",
    }
    return b64_encode(encode_utf8(json.dumps(payload, separators=(",", ":"))))


async def get_b1_from_localstorage(page) -> str:
    """从 localStorage 获取 b1 值"""
    try:
        b1 = await page.evaluate("() => window.localStorage.getItem('b1') || ''")
        logger.info(f"获取到 b1 值: {b1[:50] if b1 else 'empty'}...")
        return b1 if b1 else ""
    except Exception as e:
        logger.warning(f"获取 b1 失败: {e}")
        return ""


async def call_mnsv2(page, sign_str: str, md5_str: str) -> str:
    """
    通过 Playwright 调用 window.mnsv2 函数
    """
    # 转义特殊字符
    sign_str_escaped = sign_str.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n")
    md5_str_escaped = md5_str.replace("\\", "\\\\").replace("'", "\\'")

    try:
        # 先检查 mnsv2 是否存在
        has_mnsv2 = await page.evaluate("() => typeof window.mnsv2 === 'function'")
        if not has_mnsv2:
            logger.warning("window.mnsv2 函数不存在，尝试等待...")
            # 等待函数加载
            for i in range(10):
                await asyncio.sleep(0.5)
                has_mnsv2 = await page.evaluate("() => typeof window.mnsv2 === 'function'")
                if has_mnsv2:
                    logger.info(f"mnsv2 函数在第 {i+1} 次尝试后加载成功")
                    break
            
            if not has_mnsv2:
                logger.error("window.mnsv2 函数始终不存在，无法生成签名")
                return ""
        
        result = await page.evaluate(f"() => window.mnsv2('{sign_str_escaped}', '{md5_str_escaped}')")
        logger.info(f"mnsv2 返回值: {result[:50] if result else 'empty'}...")
        return result if result else ""
    except Exception as e:
        logger.error(f"调用 mnsv2 失败: {e}")
        return ""


async def sign_with_playwright(
    page,
    uri: str,
    data: Optional[Dict] = None,
    a1: str = "",
    method: str = "POST"
) -> Dict[str, str]:
    """
    使用 Playwright 页面环境获取签名参数
    完全对齐 MediaCrawler 的实现
    
    Args:
        page: Playwright 页面对象 (必须已打开小红书页面)
        uri: API 路径
        data: 请求数据
        a1: Cookie 中的 a1 值
        method: 请求方法 (GET/POST)
    
    Returns:
        签名参数字典 {"x-s": ..., "x-t": ..., "x-s-common": ..., "x-b3-traceid": ...}
    """
    try:
        # 从 localStorage 获取 b1
        b1 = await get_b1_from_localstorage(page)
        if not b1:
            logger.warning("未能获取 b1 值，签名可能失效")
        
        # 构建签名字符串
        sign_str = _build_sign_string(uri, data, method)
        md5_str = _md5_hex(sign_str)
        
        logger.info(f"签名字符串长度: {len(sign_str)}, MD5: {md5_str}")
        
        # 调用 mnsv2 获取 x3 值
        x3_value = await call_mnsv2(page, sign_str, md5_str)
        
        if not x3_value:
            logger.warning("mnsv2 返回空值，使用备用签名")
            return generate_fallback_signs()
        
        # 构建签名
        data_type = "object" if isinstance(data, (dict, list)) else "string"
        x_s = _build_xs_payload(x3_value, data_type)
        x_t = str(int(time.time() * 1000))
        x_s_common = _build_xs_common(a1, b1, x_s, x_t)
        
        logger.info(f"签名生成成功: x-s={x_s[:30]}..., x-t={x_t}")
        
        return {
            "x-s": x_s,
            "x-t": x_t,
            "x-s-common": x_s_common,
            "x-b3-traceid": get_trace_id(),
        }
        
    except Exception as e:
        logger.error(f"签名过程出错: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return generate_fallback_signs()


def generate_fallback_signs() -> Dict[str, str]:
    """生成备用签名（用于兜底）"""
    return {
        'x-s': '',
        'x-t': str(int(time.time() * 1000)),
        'x-s-common': '',
        'x-b3-traceid': get_trace_id()
    }


def generate_search_id() -> str:
    """生成搜索 ID"""
    timestamp = int(time.time() * 1000)
    random_part = random.randint(10000, 99999)
    raw = f"{timestamp}{random_part}"
    # 使用自定义 Base64
    return b64_encode(encode_utf8(raw))[:21]


class XHSHeaders:
    """小红书请求头管理"""
    
    DEFAULT_HEADERS = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Content-Type': 'application/json;charset=UTF-8',
        'Origin': 'https://www.xiaohongshu.com',
        'Referer': 'https://www.xiaohongshu.com/',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
    }
    
    @classmethod
    def get_headers(cls, cookie_string: str = "", signs: Dict[str, str] = None) -> Dict[str, str]:
        """获取带签名的请求头"""
        headers = cls.DEFAULT_HEADERS.copy()
        
        if cookie_string:
            headers['Cookie'] = cookie_string
        
        if signs:
            if signs.get('x-s'):
                headers['X-S'] = str(signs['x-s'])
            if signs.get('x-t'):
                headers['X-T'] = str(signs['x-t'])
            if signs.get('x-s-common'):
                headers['X-S-Common'] = str(signs['x-s-common'])
            if signs.get('x-b3-traceid'):
                headers['X-B3-Traceid'] = str(signs['x-b3-traceid'])
        
        return headers
