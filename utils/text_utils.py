import re

def clean_ansi(text):
    """Removes ANSI escape codes and normalizes line endings."""
    ansi_escape = re.compile(r'\x1B(?:[0-?]*[ -/]*[@-~]|\]0;.*?(?:\x07|\x1B\\))')
    text = ansi_escape.sub('', text).replace('\x1B', '')
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    return re.sub(r'\n{3,}', '\n\n', text).strip()

def wireshark_to_c_array(text, var_name="buf"):
    """Converts Wireshark HEX dump to C-style unsigned char array with length."""
    lines = text.strip().split('\n')
    bytes_list = []
    
    for line in lines:
        # Wireshark format: offset (6 hex) + spaces + bytes (up to 16) + spaces + ascii
        # Improved regex to handle the last byte which might not be followed by a space
        match = re.search(r'^[0-9a-fA-F]{4,}\s+((?:[0-9a-fA-F]{2}(?:\s+|$)){1,16})', line)
        if match:
            hex_part = match.group(1).strip()
            bytes_list.extend(hex_part.split())
        else:
            parts = line.split()
            if len(parts) > 1 and re.match(r'^[0-9a-fA-F]{4,}$', parts[0]):
                for p in parts[1:]:
                    if len(p) == 2 and all(c in '0123456789abcdefABCDEF' for c in p):
                        bytes_list.append(p)
                    else:
                        break

    if not bytes_list:
        return ""

    # Generate C Array
    c_array = f"unsigned char {var_name}[] = {{\n    "
    for i, b in enumerate(bytes_list):
        c_array += f"0x{b.lower()}"
        if i < len(bytes_list) - 1:
            c_array += ", "
            if (i + 1) % 8 == 0:
                c_array += "\n    "
    
    # Add Length Variable
    c_array += f"\n}};\n"
    c_array += f"unsigned int {var_name}_len = {len(bytes_list)};"
    return c_array

def c_array_to_wireshark(text):
    """Converts C-style hex array or raw hex strings back to Wireshark HEX dump."""
    # Find all hex patterns like 0xAA or just AA
    hex_values = re.findall(r'0x([0-9a-fA-F]{2})|([^a-zA-Z0-9]|^)([0-9a-fA-F]{2})([^a-zA-Z0-9]|$)', text)
    
    bytes_list = []
    for val in hex_values:
        if val[0]: # 0xAA format
            bytes_list.append(val[0].upper())
        elif val[2]: # Raw AA format
            bytes_list.append(val[2].upper())

    if not bytes_list:
        return ""

    result = []
    for i in range(0, len(bytes_list), 16):
        chunk = bytes_list[i:i+16]
        offset = f"{i:06x}"
        hex_str = " ".join(chunk)
        # Pad hex_str for alignment
        padding = " " * (48 - len(hex_str))
        
        # ASCII representation
        ascii_str = ""
        for b in chunk:
            val = int(b, 16)
            ascii_str += chr(val) if 32 <= val <= 126 else "."
            
        result.append(f"{offset} {hex_str}{padding}  {ascii_str}")
        
    return "\n".join(result)
