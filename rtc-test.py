"""Local real WebRTC data channel smoke test, direct signaling (not PeerJS cloud)."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    p=browser.new_page()
    p.set_content('<iframe id="a"></iframe><iframe id="b"></iframe>')
    try:
        result=p.evaluate('''async () => {
          const A=document.querySelector('#a').contentWindow,B=document.querySelector('#b').contentWindow;
          if (!A.RTCPeerConnection || !B.RTCPeerConnection) return {ok:false,reason:'RTCPeerConnection non disponible'};
          const a=new A.RTCPeerConnection({iceServers:[]}),b=new B.RTCPeerConnection({iceServers:[]});
          let c=a.createDataChannel('telemens', {ordered:true});
          let incoming; b.ondatachannel=e=>{incoming=e.channel;incoming.onmessage=m=>incoming.send('ACK:'+m.data)};
          const gather=pc=>pc.iceGatheringState==='complete'?Promise.resolve():new Promise((resolve,reject)=>{const timeout=setTimeout(()=>reject(Error('ICE timeout')),5000);pc.addEventListener('icegatheringstatechange',()=>{if(pc.iceGatheringState==='complete'){clearTimeout(timeout);resolve()}})});
          try {await a.setLocalDescription(await a.createOffer());await gather(a);await b.setRemoteDescription(a.localDescription);await b.setLocalDescription(await b.createAnswer());await gather(b);await a.setRemoteDescription(b.localDescription);await new Promise((resolve,reject)=>{let t=setTimeout(()=>reject(Error('DataChannel timeout')),7000);const f=()=>{clearTimeout(t);resolve()};if(c.readyState==='open')f();else c.onopen=f;});
          const answer=await new Promise((resolve,reject)=>{let t=setTimeout(()=>reject(Error('Message timeout')),3000);c.onmessage=e=>{clearTimeout(t);resolve(e.data)};c.send('telemens')});return {ok:answer==='ACK:telemens',answer,a:a.connectionState,b:b.connectionState};}
          catch(e){return {ok:false,reason:String(e),a:a.connectionState,b:b.connectionState,iceA:a.iceGatheringState,iceB:b.iceGatheringState}}
          finally{a.close();b.close()}
        }''')
        print(result)
    except Exception as e: print('RTC non réalisable :',e)
    finally: browser.close()
