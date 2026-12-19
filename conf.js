/**
 * Based on conf.js by Il Yeup, Ahn in KETI, 2017-02-23.
 * Copyright (c) 2018, OCEAN
 * All rights reserved.
 * Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:
 * 1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
 * 2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.
 * 3. The name of the author may not be used to endorse or promote products derived from this software without specific prior written permission.
 * THIS SOFTWARE IS PROVIDED BY THE AUTHOR ``AS IS'' AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
 */
// nCube-Thyme-Nodejs-2.3.3용 리소스 설정. gesture.py는 Mobius에 직접 POST한다.
var cse = {
    host: '192.168.137.1', port: '7579', name: 'Mobius', id: '/1234',
    mqttport: '1883', wsport: '7577'
};
var ae = {
    name: 'SmartHome', id: 'SSmartHome', parent: '/' + cse.name,
    appid: 'measure_co2', port: '9727', bodytype: 'json', tasport: '3105'
};
var parent = ae.parent + '/' + ae.name;
var cnt = ['gesture', 'command', 'duration', 'feedback'].map(function(name) {
    return {parent: parent, name: name};
});
module.exports = {
    useprotocol: 'http', sim: 'disable', usesecure: 'disable',
    cse: cse, ae: ae, cnt: cnt, sub: [],
    acp: {parent: parent, name: 'acp-' + ae.name, id: ae.id}
};
