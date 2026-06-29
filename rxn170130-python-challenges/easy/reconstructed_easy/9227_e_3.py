# successful Decomp link: https://pylingual.io/view_chimera?identifier=4f94a2b40dbbe4daeca8f081a4c2f32f80be46dc81299c2d4a329f2120898755
# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: H:\temp\Python38-32\ClientConnect.py
# Bytecode version: 3.8.0rc1+ (3413)
# Source timestamp: 2022-05-29 10:34:59 UTC (1653820499)

import socket
import ssl
import hashlib
from impacket.structure import Structure
from impacket.spnego import GSSAPI, ASN1_SEQUENCE, ASN1_OCTET_STRING, asn1decode, asn1encode
from impacket import ntlm, version
from TSDecode import *
from Cryptodome.Cipher import ARC4
from OpenSSL import SSL, crypto
TDPU_CONNECTION_REQUEST = 224
TPDU_CONNECTION_CONFIRM = 208
TDPU_DATA = 240
TPDU_REJECT = 80
TPDU_DATA_ACK = 96
TYPE_RDP_NEG_REQ = 1
PROTOCOL_RDP = 0
PROTOCOL_SSL = 1
PROTOCOL_HYBRID = 2
TYPE_RDP_NEG_RSP = 2
EXTENDED_CLIENT_DATA_SUPPORTED = 1
DYNVC_GFX_PROTOCOL_SUPPORTED = 2
TYPE_RDP_NEG_FAILURE = 3
SSL_REQUIRED_BY_SERVER = 1
SSL_NOT_ALLOWED_BY_SERVER = 2
SSL_CERT_NOT_ON_SERVER = 3
INCONSISTENT_FLAGS = 4
HYBRID_REQUIRED_BY_SERVER = 5
SSL_WITH_USER_AUTH_REQUIRED_BY_SERVER = 6

class TPKT(Structure):
    commonHdr = (('Version', 'B=3'), ('Reserved', 'B=0'), ('Length', '>H=len(TPDU)+4'), ('_TPDU', '_-TPDU', 'self["Length"]-4'), ('TPDU', ':=""'))

class TPDU(Structure):
    commonHdr = (('LengthIndicator', 'B=len(VariablePart)+1'), ('Code', 'B=0'), ('VariablePart', ':=""'))

    def __init__(self, data=None):
        Structure.__init__(self, data)
        self['VariablePart'] = ''

class CR_TPDU(Structure):
    commonHdr = (('DST-REF', '<H=0'), ('SRC-REF', '<H=0'), ('CLASS-OPTION', 'B=0'), ('Type', 'B=0'), ('Flags', 'B=0'), ('Length', '<H=8'))

class DATA_TPDU(Structure):
    commonHdr = (('EOT', 'B=0x80'), ('UserData', ':=""'))

    def __init__(self, data=None):
        Structure.__init__(self, data)
        self['UserData'] = ''

class RDP_NEG_REQ(CR_TPDU):
    structure = (('requestedProtocols', '<L'),)

    def __init__(self, data=None):
        CR_TPDU.__init__(self, data)
        if data is None:
            self['Type'] = TYPE_RDP_NEG_REQ

class RDP_NEG_RSP(CR_TPDU):
    structure = (('selectedProtocols', '<L'),)

class RDP_NEG_FAILURE(CR_TPDU):
    structure = (('failureCode', '<L'),)

class TSPasswordCreds(GSSAPI):

    def __init__(self, data=None):
        GSSAPI.__init__(self, data)
        del self['UUID']

    def getData(self):
        ans = pack('B', ASN1_SEQUENCE)
        ans += asn1encode(pack('B', 160) + 
            asn1encode(pack('B', ASN1_OCTET_STRING) + 
            asn1encode(self['domainName'].encode('utf-16le'))) + 
            pack('B', 161) + 
            asn1encode(pack('B', ASN1_OCTET_STRING) + 
            asn1encode(self['userName'].encode('utf-16le'))) +
            pack('B', 162) +  
            asn1encode(pack('B', ASN1_OCTET_STRING) + 
            asn1encode(self['password'].encode('utf-16le'))))
        return ans

class TSCredentials(GSSAPI):

    def __init__(self, data=None):
        GSSAPI.__init__(self, data)
        del self['UUID']

    def getData(self):
        credentials = pack('B', 161)
        credentials += asn1encode(pack('B', ASN1_OCTET_STRING) + asn1encode(self['credentials']))
        ans = pack('B', ASN1_SEQUENCE)
        ans += asn1encode(pack('B', 160) + asn1encode(pack('B', 2) + asn1encode(pack('B', self['credType']))) + credentials)
        return ans

class TSRequest(GSSAPI):

    def __init__(self, data=None):
        GSSAPI.__init__(self, data)
        del self['UUID']

    def fromString(self, data=None):
        next_byte = unpack('B', data[:1])[0]
        if next_byte != ASN1_SEQUENCE:
            raise Exception('SEQUENCE expected! (%x)' % next_byte)
        data = data[1:]
        decode_data, total_bytes = asn1decode(data)
        next_byte = unpack('B', decode_data[:1])[0]
        if next_byte != 160:
            raise Exception('0xa0 tag not found %x' % next_byte)
        decode_data = decode_data[1:]
        next_bytes, total_bytes = asn1decode(decode_data)
        if unpack('B', next_bytes[0:1])[0] != 2:
            raise Exception('INTEGER tag not found %r' % next_byte)
        next_byte, _ = asn1decode(next_bytes[1:])
        self['Version'] = unpack('B', next_byte)[0]
        decode_data = decode_data[total_bytes:]
        next_byte = unpack('B', decode_data[:1])[0]
        if next_byte == 161:
            decode_data, total_bytes = asn1decode(decode_data[1:])
            next_byte = unpack('B', decode_data[:1])[0]
            if next_byte != ASN1_SEQUENCE:
                raise Exception('ASN1_SEQUENCE tag not found %r' % next_byte)
            decode_data, total_bytes = asn1decode(decode_data[1:])
            next_byte = unpack('B', decode_data[:1])[0]
            if next_byte != ASN1_SEQUENCE:
                raise Exception('ASN1_SEQUENCE tag not found %r' % next_byte)
            decode_data, total_bytes = asn1decode(decode_data[1:])
            next_byte = unpack('B', decode_data[:1])[0]
            if next_byte != 160:
                raise Exception('0xa0 tag not found %r' % next_byte)
            decode_data, total_bytes = asn1decode(decode_data[1:])
            next_byte = unpack('B', decode_data[:1])[0]
            if next_byte != ASN1_OCTET_STRING:
                raise Exception('ASN1_OCTET_STRING tag not found %r' % next_byte)
            decode_data2, total_bytes = asn1decode(decode_data[1:])
            self['NegoData'] = decode_data2
            decode_data = decode_data[total_bytes + 1:]
        if next_byte == 162:
            decode_data, total_bytes = asn1decode(decode_data[1:])
            next_byte = unpack('B', decode_data[:1])[0]
            if next_byte != ASN1_OCTET_STRING:
                raise Exception('ASN1_OCTET_STRING tag not found %r' % next_byte)
            decode_data2, total_bytes = asn1decode(decode_data[1:])
            self['authInfo'] = decode_data2
            decode_data = decode_data[total_bytes + 1:]
        if next_byte == 163:
            decode_data, total_bytes = asn1decode(decode_data[1:])
            next_byte = unpack('B', decode_data[:1])[0]
            if next_byte != ASN1_OCTET_STRING:
                raise Exception('ASN1_OCTET_STRING tag not found %r' % next_byte)
            decode_data2, total_bytes = asn1decode(decode_data[1:])
            self['pubKeyAuth'] = decode_data2

    def getData(self):
        if 'pubKeyAuth' in self.fields:
            pubKeyAuth = pack('B', 163)
            pubKeyAuth += asn1encode(pack('B', ASN1_OCTET_STRING) + asn1encode(self['pubKeyAuth']))
        else:
            pubKeyAuth = b''
        if 'authInfo' in self.fields:
            authInfo = pack('B', 162)
            authInfo += asn1encode(pack('B', ASN1_OCTET_STRING) + asn1encode(self['authInfo']))
        else:
            authInfo = b''
        if 'NegoData' in self.fields:
            negoData = pack('B', 161)
            negoData += asn1encode(pack('B', ASN1_SEQUENCE) + asn1encode(pack('B', ASN1_SEQUENCE) + asn1encode(pack('B', 160) + asn1encode(pack('B', ASN1_OCTET_STRING) + asn1encode(self['NegoData'])))))
        else:
            negoData = b''
        ans = pack('B', ASN1_SEQUENCE)
        ans += asn1encode(pack('B', 160) + asn1encode(pack('B', 2) + asn1encode(pack('B', 2))) + negoData + authInfo + pubKeyAuth)
        return ans

class SPNEGOCipher:

    def __init__(self, flags, randomSessionKey):
        self.__flags = flags
        if self.__flags & ntlm.NTLMSSP_NEGOTIATE_EXTENDED_SESSIONSECURITY:
            self.__clientSigningKey = ntlm.SIGNKEY(self.__flags, randomSessionKey)
            self.__serverSigningKey = ntlm.SIGNKEY(self.__flags, randomSessionKey, 'Server')
            self.__clientSealingKey = ntlm.SEALKEY(self.__flags, randomSessionKey)
            self.__serverSealingKey = ntlm.SEALKEY(self.__flags, randomSessionKey, 'Server')
            cipher3 = ARC4.new(self.__clientSealingKey)
            self.__clientSealingHandle = cipher3.encrypt
            cipher4 = ARC4.new(self.__serverSealingKey)
            self.__serverSealingHandle = cipher4.encrypt
        else:
            self.__clientSigningKey = randomSessionKey
            self.__serverSigningKey = randomSessionKey
            self.__clientSealingKey = randomSessionKey
            self.__clientSealingKey = randomSessionKey
            cipher = ARC4.new(self.__clientSigningKey)
            self.__clientSealingHandle = cipher.encrypt
            self.__serverSealingHandle = cipher.encrypt
        self.__sequence = 0

    def encrypt(self, plain_data):
        if self.__flags & ntlm.NTLMSSP_NEGOTIATE_EXTENDED_SESSIONSECURITY:
            sealedMessage, signature = ntlm.SEAL(self.__flags, self.__clientSigningKey, self.__clientSealingKey, plain_data, plain_data, self.__sequence, self.__clientSealingHandle)
        else:
            sealedMessage, signature = ntlm.SEAL(self.__flags, self.__clientSigningKey, self.__clientSealingKey, plain_data, plain_data, self.__sequence, self.__clientSealingHandle)
        self.__sequence += 1
        return (signature, sealedMessage)

    def decrypt(self, answer):
        if self.__flags & ntlm.NTLMSSP_NEGOTIATE_EXTENDED_SESSIONSECURITY:
            answer, signature = ntlm.SEAL(self.__flags, self.__serverSigningKey, self.__serverSealingKey, answer, answer, self.__sequence, self.__serverSealingHandle)
        else:
            answer, signature = ntlm.SEAL(self.__flags, self.__serverSigningKey, self.__serverSealingKey, answer, answer, self.__sequence, self.__serverSealingHandle)
            self.__sequence += 1
        return (signature, answer)

def clientConnect(host, port, username, password, domain, connect=True, connection_timeout=3):
    print(username, password)
    tpkt = TPKT()
    tpdu = TPDU()
    rdp_neg = RDP_NEG_REQ()
    rdp_neg['Type'] = TYPE_RDP_NEG_REQ
    rdp_neg['requestedProtocols'] = PROTOCOL_HYBRID | PROTOCOL_SSL
    tpdu['VariablePart'] = rdp_neg.getData()
    tpdu['Code'] = TDPU_CONNECTION_REQUEST
    tpkt['TPDU'] = tpdu.getData()
    s = socket.socket()
    s.connect((host, 3389))
    s.sendall(tpkt.getData())
    pkt = s.recv(8192)
    tpkt.fromString(pkt)
    tpdu.fromString(tpkt['TPDU'])
    cr_tpdu = CR_TPDU(tpdu['VariablePart'])
    if cr_tpdu['Type'] == TYPE_RDP_NEG_FAILURE:
        rdp_failure = RDP_NEG_FAILURE(tpdu['VariablePart'])
        rdp_failure.dump()
        print("Server doesn't support PROTOCOL_HYBRID, hence we can't use CredSSP to check credentials")
        return 0
    rdp_neg.fromString(tpdu['VariablePart'])
    ctx = SSL.Context(SSL.TLSv1_2_METHOD)
    ctx.set_cipher_list(b'RC4,AES')
    tls = SSL.Connection(ctx, s)
    tls.set_connect_state()
    tls.do_handshake()
    auth = ntlm.getNTLMSSPType1('', '', True, use_ntlmv2=True)
    ts_request = TSRequest()
    ts_request['NegoData'] = auth.getData()
    tls.send(ts_request.getData())
    buff = tls.recv(4096)
    ts_request.fromString(buff)
    lmhash = ''
    nthash = ''
    type3, exportedSessionKey = ntlm.getNTLMSSPType3(auth, ts_request['NegoData'], username, password, domain, lmhash, nthash, use_ntlmv2=True)
    server_cert = tls.get_peer_certificate()
    pkey = server_cert.get_pubkey()
    dump = crypto.dump_privatekey(crypto.FILETYPE_ASN1, pkey)
    dump = dump[7:]
    clientNonce = 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'.encode()
    dump = b'0' + asn1encode(dump)
    cipher = SPNEGOCipher(type3['flags'], exportedSessionKey)
    signature, cripted_key = cipher.encrypt(dump)
    ts_request['NegoData'] = type3.getData()
    ts_request['clientNonce'] = clientNonce
    ts_request['pubKeyAuth'] = signature.getData() + cripted_key
    try:
        tls.send(ts_request.getData())
        buff = tls.recv(1024)
    except Exception as err:
        if str(err).find('denied') > 0:
            print('Access Denied')
        else:
            print(str(err))
        return 0
    try:
        print('Trying to verify: %s : %s' % (username, password))
        ts_request = TSRequest(buff)
        signature, plain_text = cipher.decrypt(ts_request['pubKeyAuth'])
        if username != '' and password != '':
            print('Found valid credentials: ' + username + ':' + password)
            return '%s::%s' % (username, password)
    except Exception as err:
        print(username, password, str(err))
        return 0
    if connect == True:
        tsp = TSPasswordCreds()
        tsp['domainName'] = domain
        tsp['userName'] = username
        tsp['password'] = password
        tsc = TSCredentials()
        tsc['credType'] = 1
        tsc['credentials'] = tsp.getData()
        signature, cripted_creds = cipher.clientEncrypt(tsc.getData())
        ts_request = TSRequest()
        ts_request['authInfo'] = signature.getData() + cripted_creds
        tls.send(ts_request.getData())
        print('Credentials sent')
        return (username, password)
    return 0