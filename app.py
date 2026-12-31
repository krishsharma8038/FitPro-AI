"""FitPro AI interactive edition. Keep the complete project together.
Run: python -m streamlit run app.py
"""
import hashlib
import os
import tempfile
from pathlib import Path
import shutil

import streamlit as st
import streamlit.components.v1 as components
from engine import GYM, DEFAULT_MODEL, reply

st.set_page_config(page_title="FitPro AI | Membership Concierge", page_icon="⚡", layout="wide", initial_sidebar_state="collapsed")

def secret(name, default=""):
    if os.getenv(name):
        return os.environ[name]
    try:
        return st.secrets.get(name, default)
    except (FileNotFoundError, KeyError):
        return default

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FitPro AI</title>
<style>
*{box-sizing:border-box}html{color-scheme:light}body{margin:0;background:#f0f3f8;color:#101828;font:14px/1.55 system-ui,Segoe UI,sans-serif}
button,input,select{font:inherit}button{cursor:pointer}button:disabled{cursor:not-allowed;opacity:.55}button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #77951d;outline-offset:3px}
button{transition:background .16s,color .16s,border .16s,transform .16s}
button:not(:disabled):active{transform:scale(.98)}
[hidden]{display:none!important}.shell{max-width:1260px;margin:auto;padding:22px 22px 25px}
.brandbar,.brand,.status{display:flex;align-items:center;gap:11px}.brandbar{justify-content:space-between;margin-bottom:17px}.mark{width:44px;height:44px;border-radius:13px;background:#101828;color:#d4fa55;display:grid;place-items:center;font-size:24px;box-shadow:0 5px 12px #15233822}.brand strong{font-size:22px;letter-spacing:-.9px;line-height:1.1}.brand strong span{color:#526c00}.brand small{display:block;color:#536176;font-size:11px;font-weight:650}.status{font-size:12px;font-weight:750;border:1px solid #c8d8b2;background:#f8fff0;color:#36550a;border-radius:30px;padding:7px 12px;white-space:nowrap}.status i{width:8px;height:8px;border-radius:50%;background:#6c9b1d;box-shadow:0 0 0 3px #e6f1cf}
.hero{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(250px,.8fr);gap:24px;align-items:center;padding:32px 35px;background:radial-gradient(circle at 83% 29%,#35495d 0,#1d2a3d 35%,#101828 78%);border-radius:25px;color:white;overflow:hidden;box-shadow:0 12px 26px #16273b1b}
.eyebrow{font-size:11px;font-weight:850;letter-spacing:1.8px;color:#d4fa55}.hero h1{font-size:clamp(37px,5vw,63px);letter-spacing:-2.9px;line-height:1.02;margin:12px 0}.hero h1 em{font-style:normal;color:#d4fa55}.hero p{color:#d3dce9;font-size:15px;margin:0 0 20px;max-width:550px}
.actions{display:flex;gap:8px;flex-wrap:wrap}.action{border:1px solid #5e7085;background:#27374d;color:#f7fafc;font-weight:750;font-size:12px;border-radius:10px;padding:10px 13px}.action:hover{background:#eaf6be;color:#101828;border-color:#eaf6be}.action.primary{background:#d4fa55;color:#101828;border-color:#d4fa55}.action.primary:hover{background:#bce43d}
.notice{font-size:11px;color:#536176;margin:12px 0 18px}
.arena{position:relative;display:flex;justify-content:center;align-items:flex-end;gap:8px;isolation:isolate;padding:26px 5px 6px;min-height:198px}.arena:before{position:absolute;content:"";width:95%;height:41px;bottom:25px;left:2.5%;background:#0b13217d;border:1px solid #74869b55;border-radius:50%;z-index:-1;transform:rotate(-2deg)}
.toy-wrap{text-align:center;min-width:0;flex:1;max-width:160px}.toy{position:relative;width:128px;height:143px;border:0;background:transparent;display:block;margin:auto;padding:0;outline-offset:1px;filter:drop-shadow(0 6px 5px #0005);--lookx:0px;--looky:0px;--tilt:0deg;transform:rotate(var(--tilt));transition:transform .18s}
.toy:hover{transform:translateY(-6px) rotate(var(--tilt))}.toy:active{transform:translateY(-2px) scale(.97)}.toy .head{position:absolute;width:54px;height:47px;left:37px;top:12px;background:linear-gradient(135deg,#f7fadd,#d4fa55 56%,#97ba28);border-radius:18px 18px 15px 15px;border:2px solid #142337;box-shadow:inset 0 -6px 0 #7b9b2440;z-index:4}
.toy .head:before{content:"";position:absolute;left:6px;right:6px;top:4px;height:7px;background:#26374d;border-radius:7px}
.eye{position:absolute;width:11px;height:13px;border-radius:50%;background:white;top:17px;box-shadow:0 0 0 1px #334157}.eye.l{left:10px}.eye.r{right:10px}.eye:after{content:"";position:absolute;left:3px;top:4px;width:5px;height:6px;background:#101828;border-radius:100%;transform:translate(var(--lookx),var(--looky))}
.mouth{position:absolute;left:20px;top:32px;width:13px;height:6px;border-radius:0 0 10px 10px;background:#203047}.toy:hover .mouth{height:10px;width:15px;left:19px;border-radius:50%;background:#22344b}
.torso{position:absolute;left:35px;top:59px;width:58px;height:49px;background:linear-gradient(130deg,#536d89,#23344e);border:2px solid #101828;border-radius:17px 17px 12px 12px;z-index:3;box-shadow:inset 0 -7px 0 #0c142955}.torso:after{content:"FP";position:absolute;top:9px;left:14px;font-weight:900;color:#d4fa55;font-size:17px;letter-spacing:-1px}
.leg{position:absolute;width:16px;height:35px;top:100px;background:linear-gradient(90deg,#526781,#1f2d40);border:2px solid #101828;border-radius:8px;transform-origin:50% 0;z-index:1}.leg.l{left:42px}.leg.r{right:42px}.leg:after{content:"";position:absolute;bottom:-3px;left:-3px;width:22px;height:11px;background:#d4fa55;border:2px solid #101828;border-radius:7px}
.arm{position:absolute;width:19px;height:39px;top:61px;background:linear-gradient(90deg,#e6fb99,#9abf37);border:2px solid #142337;border-radius:9px;transform-origin:50% 7px;z-index:2}.arm.l{left:22px}.arm.r{right:22px}.dumbbell{position:absolute;bottom:1px;left:-10px;width:35px;height:7px;border-radius:3px;background:#8595a7;transform:rotate(90deg)}.dumbbell:before,.dumbbell:after{content:"";position:absolute;top:-7px;width:9px;height:21px;border-radius:3px;border:1px solid #101828;background:linear-gradient(90deg,#677b91,#25354b)}.dumbbell:before{left:0}.dumbbell:after{right:0}
.lifter .arm.l{animation:curlL 1.5s ease-in-out infinite alternate}.lifter .arm.r{animation:curlR 1.5s ease-in-out infinite alternate}.lifter .head{animation:nod 1.5s ease-in-out infinite alternate}
.runner .head{background:linear-gradient(135deg,#e9f4fe,#9dc9fb 55%,#6091d0)}.runner .torso{background:linear-gradient(130deg,#d4fa55,#8fab29)}.runner .torso:after{color:#17263a}.runner .arm{background:linear-gradient(90deg,#c8e4ff,#70a9ea)}.runner .arm.l,.runner .leg.r{animation:runL .68s ease-in-out infinite alternate}.runner .arm.r,.runner .leg.l{animation:runR .68s ease-in-out infinite alternate}.runner .head{animation:bob .34s ease-in-out infinite alternate}.runner .leg:after{background:#92c5fa}
@keyframes curlL{from{transform:rotate(30deg)}to{transform:rotate(142deg)}}@keyframes curlR{from{transform:rotate(-30deg)}to{transform:rotate(-142deg)}}@keyframes nod{from{transform:rotate(-4deg)}to{transform:rotate(4deg)}}@keyframes runL{from{transform:rotate(-28deg)}to{transform:rotate(31deg)}}@keyframes runR{from{transform:rotate(31deg)}to{transform:rotate(-28deg)}}@keyframes bob{to{transform:translateY(-4px)}}
.toy.hit{animation:boing .52s ease-out}@keyframes boing{0%,100%{transform:translateY(0)}35%{transform:translateY(-16px) rotate(-9deg) scale(1.08)}70%{transform:translateY(2px) rotate(5deg)}}
.toy-name{font-size:12px;color:#ecf3fb;font-weight:800}.toy-count{font-size:10px;color:#b5c4d5}.toy-talk{font-size:11px;color:#d4fa55;min-height:18px;line-height:1.3;font-weight:750;margin:4px -6px 0}.hero .toy-tip{font-size:10px;color:#b5c4d5;text-align:center;margin:5px 0 0}
.layout{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(310px,1fr);gap:20px;align-items:start}.card{background:#fff;border:1px solid #dbe2eb;border-radius:20px;box-shadow:0 5px 18px #10182809;min-width:0}.headbar{display:flex;justify-content:space-between;gap:12px;align-items:center;padding:19px 20px;border-bottom:1px solid #e5ebf1}.assistant-id{display:flex;gap:11px;align-items:center}.assist-icon{width:42px;height:42px;border-radius:13px;background:#101828;color:#d4fa55;display:grid;place-items:center;font-size:21px;flex:none}.title{font-weight:850;font-size:21px;letter-spacing:-.65px;line-height:1.2}.sub{color:#536176;font-size:12px;margin-top:4px}.smallbtn{color:#101828;background:#fff;border:1px solid #b7c4d3;padding:9px 12px;border-radius:10px;font-weight:750;font-size:12px;white-space:nowrap}.smallbtn:hover,.quick button:hover{background:#eaf6be;color:#101828;border-color:#718b17}
.history{height:350px;overflow-y:auto;overscroll-behavior:contain;padding:18px 20px;scrollbar-width:thin;scrollbar-color:#aebcc9 transparent}.chatrow{display:flex;align-items:flex-start;gap:9px;margin-bottom:16px}.chatrow.user{justify-content:flex-end}.avatar{width:29px;height:29px;background:#101828;color:#d4fa55;display:grid;place-items:center;border-radius:9px;font-weight:bold;flex:none}.chatbody{max-width:88%;min-width:0}.chatname{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;color:#536176;margin-bottom:4px}.user .chatname{text-align:right}.bubble{background:#edf2f8;border:1px solid #dbe3ed;color:#101828;line-height:1.65;padding:11px 14px;border-radius:4px 15px 15px 15px;overflow-wrap:anywhere;white-space:pre-wrap}.user .bubble{background:#18283d;color:white;border-color:#18283d;border-radius:15px 4px 15px 15px}.source{font-size:10px;color:#536176;margin-top:5px;overflow-wrap:anywhere}.typing .bubble{color:#536176;font-style:italic}
.underchat{padding:0 20px 16px}.label{font-size:10px;font-weight:850;text-transform:uppercase;letter-spacing:1.2px;color:#536176;margin:0 0 9px}.quick{display:grid;grid-template-columns:1fr 1fr;gap:8px}.quick button{border:1px solid #b7c4d3;color:#101828;background:white;border-radius:10px;padding:11px 8px;font-size:12px;font-weight:750}.compose{display:flex;gap:8px;align-items:center;border:1px solid #b7c4d3;background:white;border-radius:13px;padding:5px;margin-top:14px}.compose:focus-within{outline:2px solid #84a518;outline-offset:2px}.compose input{border:0;background:white;color:#101828;min-width:0;flex:1;padding:9px 7px;outline:none;font-size:13px}.compose input:focus-visible{outline:none}.compose input::placeholder{color:#536176;opacity:1}.send,.cta{background:#d4fa55;color:#101828;border:1px solid #98b337;font-weight:850;border-radius:9px;padding:10px 13px}.send:hover,.cta:hover{background:#bce43d;color:#101828}.chat-note{font-size:11px;color:#536176;margin:8px 0 0}.ai-control{display:flex;align-items:center;gap:7px;margin-top:8px;color:#536176;font-size:11px}
.details{padding:19px 20px}.tabs{display:flex;gap:4px;background:#eef2f6;padding:4px;border-radius:11px;margin:15px 0}.tabs button{flex:1;border:none;background:transparent;color:#536176;font-weight:800;border-radius:8px;padding:10px 7px;font-size:12px}.tabs button:hover{color:#101828;background:#e2ebd4}.tabs button[aria-selected=true]{background:#fff;color:#395000;box-shadow:0 2px 6px #0000000d}.plan{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;margin:0 0 9px;padding:14px;color:#101828;background:#f8fafc;border:1px solid #dbe2eb;border-radius:14px;text-align:left}.plan:hover{background:#eaf6be;color:#101828;border-color:#718b17}.plan.selected{background:#edf8ca;border:2px solid #78961f;padding:13px}.plan .planname{font-size:14px;font-weight:850;display:flex;gap:7px;align-items:center}.plandetail{font-size:11px;color:#536176;margin-top:4px}.planprice{font-size:21px;font-weight:850;letter-spacing:-.8px;white-space:nowrap}.check{width:16px;height:16px;border:1px solid #b7c4d3;border-radius:50%;background:#fff;display:grid;place-items:center;font-size:11px}.selected .check{background:#526c00;border-color:#526c00;color:white}.plan-summary{padding:12px 13px;background:#edf4dc;border:1px solid #d8e5bf;border-radius:12px;font-size:12px;color:#314617;margin:10px 0}.cta{width:100%;margin-top:4px}.field{display:block;font-size:12px;color:#101828;font-weight:750;margin:12px 0 5px}.field-input{width:100%;border:1px solid #b7c4d3;border-radius:9px;padding:10px;background:white;color:#101828;min-width:0}.consent{display:flex;gap:8px;align-items:flex-start;color:#536176;font-size:12px;margin:15px 0}.consent input{flex:none;margin-top:3px;accent-color:#526c00}.result{background:#edf4dc;color:#314617;border:1px solid #d8e5bf;padding:10px;border-radius:10px;margin-top:12px;font-size:12px}.form-error{color:#9b1c1c;font-size:12px}.form-tools{display:flex;gap:7px;flex-wrap:wrap;margin-top:9px}.footnote{font-size:11px;color:#536176;margin:10px 0 0}.footer{border-top:1px solid #dbe2eb;margin-top:20px;padding-top:13px;color:#536176;font-size:11px}
@media(max-width:900px){.shell{padding:14px}.hero{padding:26px;grid-template-columns:1.3fr 1fr;gap:12px}.hero h1{font-size:44px}.layout{gap:12px}.headbar,.details{padding:15px}.history{padding:15px}.underchat{padding:0 15px 14px}.toy{transform:scale(.9) rotate(var(--tilt));transform-origin:center bottom}.toy:hover{transform:scale(.94) translateY(-4px) rotate(var(--tilt))}}
@media(max-width:720px){.hero{grid-template-columns:1fr;padding:22px}.hero h1{font-size:42px;letter-spacing:-1.7px}.arena{padding-top:0;min-height:166px}.hero .toy-tip{margin-top:1px}.layout{grid-template-columns:1fr}.history{height:320px}.brand strong{font-size:20px}.status{font-size:10px;padding:6px 8px}.notice{margin:10px 0 14px}.headbar{gap:5px}.title{font-size:19px}.bubble{font-size:13px}}
@media(max-width:350px){.shell{padding:9px}.hero{padding:16px}.quick{grid-template-columns:1fr}.planprice{font-size:18px}.brand strong{font-size:17px}.status{font-size:9px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
.foot{display:grid;grid-template-columns:1fr 1fr 1.25fr;gap:26px;background:#132139;color:#dce5f2;padding:28px;border-radius:20px;margin-top:22px;overflow-wrap:anywhere}
.foot strong{font-size:18px;color:white;letter-spacing:-.4px}.foot p{white-space:pre-wrap}
.foot button:not(.cta),.foot a{display:block;padding:5px 0;color:#d4fa55;background:none;border:0;text-align:left;font-weight:650}
.foot button:hover,.foot a:hover{text-decoration:underline}.foot label,.foot small{display:block;margin:9px 0;font-size:12px}.foot select,.foot textarea{display:block;width:100%;font:inherit;font-size:14px;border-radius:8px;margin-top:4px;padding:8px;color:#101828;background:white}
.credit{grid-column:1/-1;border-top:1px solid #465369;padding-top:14px}
#news{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(285px,100%),1fr));gap:14px}
#news article{border-left:5px solid #a4ce25;background:white;padding:18px;border-radius:12px;margin-bottom:16px;overflow-wrap:anywhere}
#news article.event{border-color:#638dd6}#news h2{font-size:19px;margin:4px 0}#news p{white-space:pre-wrap;margin:0}
@media(max-width:720px){.foot{grid-template-columns:1fr;padding:20px}}
@font-face{font-family:DM;src:url(dm.woff2);font-weight:100 1000;font-display:swap}
@font-face{font-family:Club;src:url(club.woff2);font-weight:800;font-style:italic;font-display:swap}
body{background:#f3f5f7;font-family:DM,Arial,sans-serif;color:#121c2e}
.shell{max-width:1196px;padding:20px 26px}
.brandbar{margin-bottom:19px}.brand{min-width:0}.brand strong{font-size:24px;font-weight:900;letter-spacing:-1px;overflow-wrap:anywhere}.brand small{font-weight:550;font-size:12px}
.mark,.assist-icon,.avatar{background:#142033;color:#d1fc50;position:relative;font-size:0}
.mark:before,.assist-icon:before,.avatar:before{content:"";width:52%;height:60%;background:currentColor;clip-path:polygon(38% 0,100% 0,58% 40%,90% 40%,14% 100%,35% 57%,5% 57%)}
.mark{flex:none;transform:skew(-6deg);border-radius:11px}.status{background:transparent;border:none;font-size:13px;color:#344254}
.hero{position:relative;isolation:isolate;background:linear-gradient(112deg,#0e182b 36%,#21365a);padding:29px 38px;grid-template-columns:1.4fr 1fr;border-radius:24px;box-shadow:none}
.hero:before{content:"";position:absolute;inset:0;z-index:-1;background:repeating-linear-gradient(117deg,transparent 0 40px,#ffffff09 41px 42px),radial-gradient(ellipse at 80% 64%,#408bc24d,transparent 36%);mask-image:linear-gradient(90deg,transparent 32%,black)}
.hero h1{font:italic 800 clamp(60px,6.1vw,83px)/.92 Club,Impact,sans-serif;letter-spacing:-1.6px;text-transform:uppercase;margin:10px 0 24px}
.hero h1 em{font-style:italic;color:#d4fa55}.hero .eyebrow{color:#b0c3dd;font-size:10px;letter-spacing:2.5px}
.actions{gap:9px}.action,.smallbtn,.cta,.send,.tabs button{min-height:44px;font-size:14px;letter-spacing:-.2px}
.action{padding:8px 17px;background:#ffffff0a;border-color:#ffffff55}.hero .toy-tip{font:500 12px DM,sans-serif;color:#cbd9ec;margin:6px auto 0}
.arena{padding:6px 0 0;gap:10px}.arena:before{bottom:47px;background:#07152c75;border:1px solid #78aada80;box-shadow:0 0 0 7px #6589b222,0 0 0 15px #6589b211}
.toy-talk{font-size:12px;margin-top:6px;height:31px}.toy-count{display:inline;margin-left:6px;font-size:11px}.toy-name{display:inline;font-size:13px}
.toy-wrap{max-width:168px}.toy{margin:0 auto 8px;touch-action:manipulation}.notice{display:none}
.layout{margin-top:20px;gap:18px;grid-template-columns:minmax(0,1.45fr) minmax(340px,1fr)}
.card{border:1px solid #dfe4ea;box-shadow:0 4px 12px #13264305;border-radius:20px;scroll-margin:12px}
#chat-panel{display:flex;flex-direction:column}.headbar{padding:19px 22px}.title{font-size:23px;letter-spacing:-.9px}.sub{font-size:13px}
.history{height:222px;flex:1 0 222px;max-height:340px;padding:21px;overscroll-behavior:auto;overflow-anchor:none}
.bubble{font-size:15px;border:0;padding:13px 16px;line-height:1.5;background:#eef2f7}.chatrow{animation:slide .21s ease-out}.source{font-size:12px}
.underchat{padding:0 20px 18px}.quick{display:flex;flex-wrap:wrap;gap:7px}.quick button{font-size:13px;border-radius:24px;padding:9px 13px;border-color:#cbd5e2;font-weight:650;min-height:41px}
.compose{padding:6px;border-color:#adbacc}.compose input,.field-input,.foot textarea,.foot select{font-size:16px}.send{min-width:80px}.chat-note,.footnote{font-size:12px}
.details{padding:22px}.tabs{margin:18px 0}.tabs button[aria-selected=true]{background:#162337;color:white}.label{font-size:11px}.plan{background:white;padding:15px 16px;border-radius:13px;transition:background .18s,border-color .18s}.plan.selected{background:#f4fcdd;border:1px solid #759617;padding:15px 16px;box-shadow:inset 0 0 0 1px #759617}
.plan .planname{font-size:16px;letter-spacing:-.3px}.plandetail{margin-left:23px;font-size:12px}.planprice{font-size:23px}.plan-summary{font-size:13px}
#news:not(:empty){margin-top:18px}#news article{margin:0;border:1px solid #dae0e7;border-left:5px solid #a4ce25}#news article.event{border-left-color:#638dd6}
#news small{color:#496078;font-weight:700}.foot{padding:30px;gap:28px}.foot strong{font-size:20px}.foot button:not(.cta),.foot a{min-height:42px;padding:10px 0}.foot .credit{margin:0}
button{touch-action:manipulation}.cta:disabled{background:#e8edf3;color:#46566b;border-color:#dae2e8;opacity:1}
@keyframes slide{from{opacity:.35;transform:translateY(5px)}to{opacity:1;transform:none}}
#plans-pane,#trial-pane{animation:slide .2s ease-out}
@media(min-width:801px){.layout{align-items:stretch}#chat-panel{align-self:start}.history{height:236px;flex:0 0 236px}}
@media(max-width:1000px){.hero{padding:24px;gap:8px}.action{font-size:13px;padding:8px 12px}.shell{padding:16px}.layout{gap:13px}}
@media(max-width:800px){
.shell{padding:12px 12px max(20px,env(safe-area-inset-bottom))}.brandbar{margin:2px 3px 13px}.brand strong{font-size:21px}.mark{width:38px;height:38px}.status{padding:0;font-size:11px}
.hero{grid-template-columns:1fr 1fr;gap:0;position:relative;overflow:visible;border-radius:18px;padding:12px 13px 17px;margin-bottom:72px}
.hero:before{border-radius:18px}.hero h1{font-size:clamp(35px,7.7vw,55px);margin:0 0 0 3px;letter-spacing:-.8px;line-height:.98}
.hero .eyebrow,.hero .toy-tip,.toy-name,.toy-count{display:none}.arena{min-height:0;height:110px;padding:0;gap:0;align-items:center}.arena:before{bottom:2px;height:20px}
.toy-wrap{position:relative;height:102px;display:flex;justify-content:center;align-items:center}
.toy{margin:0;flex:none;transform-origin:center;scale:.63}.toy-talk{display:none}.toy-wrap:has(.hit) .toy-talk,.toy-wrap:focus-within .toy-talk{display:block;position:absolute;left:50%;bottom:-15px;transform:translateX(-50%);background:#d4fa55;color:#101828;border-radius:6px;font-size:10px;padding:3px 5px;width:82px;height:auto;margin:0;pointer-events:none}
.actions{position:absolute;top:calc(100% + 12px);left:0;width:100%;display:grid;grid-template-columns:repeat(3,1fr);gap:3px;padding:4px;background:#e1e7ee;border-radius:13px}
.actions button{padding:6px 3px;background:transparent;color:#33435c;font-size:14px;border:none}.actions button[aria-pressed=true]{background:#142239;color:#d4fa55}
.layout{display:block;margin-top:12px}.details .tabs,.details>.sub{display:none}.details>.title{margin-bottom:16px}
body[data-view=chat] #details-panel,body:not([data-view=chat]) #chat-panel{display:none}
.headbar,.details{padding:16px}.title{font-size:20px}.history{padding:14px;flex:0 0 215px;height:215px}.underchat{padding:0 14px 14px}.bubble{font-size:14px}.chatname{font-size:10px}.assist-icon{height:36px;width:36px}.smallbtn{font-size:12px;padding:8px}.sub{font-size:12px}.quick{display:grid;grid-template-columns:1fr 1fr;gap:6px}.quick button{min-height:44px;font-size:13px;padding:6px 2px;border-radius:11px}
.foot{grid-template-columns:1fr 1fr;padding:20px;gap:18px}.foot form{grid-column:1/-1}.foot strong{font-size:17px}.foot button:not(.cta),.foot a{min-height:44px}.foot p{font-size:13px}.foot a{font-size:13px}
.compose input{width:100%}.send{min-width:56px;padding:8px}.field-input{min-height:46px}.consent{font-size:13px}.consent input{width:18px;height:18px}.planprice{font-size:21px}
#news:not(:empty){margin-top:78px}#news article{padding:12px}
}
@media(max-width:375px){.hero h1{font-size:31px}.toy{scale:.52}.toy-talk{max-width:68px}.foot{grid-template-columns:1fr}.quick button{font-size:12px}.assist-icon{display:none}.brand small{font-size:11px}.plan,.plan.selected{padding:12px}}
.mark,.avatar,.assist-icon{display:flex;align-items:center;justify-content:center}
.arena:before{bottom:63px}.hero>div{min-width:0}
@media(max-width:800px){
.hero{grid-template-columns:1.06fr 1fr}.hero h1{font-size:0;line-height:1}
.hero h1:before,.hero h1:after{display:block;font-size:clamp(32px,9.2vw,55px);letter-spacing:-.4px;white-space:nowrap}
.hero h1:before{content:"TRAIN HARD."}.hero h1:after{content:"START HERE.";color:#d4fa55}
.arena:before{bottom:9px;width:85%;left:7%}.toy-wrap{width:50%;max-width:95px}.toy{min-width:128px}
.toy-wrap:last-child .toy-talk{left:40%}
.history{flex-basis:160px;height:160px}.history:has(.user){flex-basis:235px;height:235px}
.foot{overflow-wrap:anywhere}.foot>div{min-width:0}
}
@media(max-width:355px){.hero{padding:10px 7px}.hero h1:before,.hero h1:after{font-size:29px}.actions button{font-size:13px}}
</style>
</head>
<body data-view="chat">
<main class="shell" id="shell"><div id="clock" role="timer" style="padding:9px 15px;background:#142239;color:#dbfc64;text-align:center;font:600 14px system-ui;border-radius:12px"></div>
<div class="brandbar"><div class="brand"><div class="mark" aria-hidden="true"></div><div><strong>FITPRO<span> AI</span></strong><small>Membership assistant</small></div></div><div class="status"><i></i><span id="connection">Connecting…</span></div></div>
<section class="hero"><div><div class="eyebrow">FITNESS MEMBERSHIP ASSISTANT</div><h1>Train smarter.<br><em>Start here.</em></h1><div class="actions"><button type="button" class="action primary" aria-pressed="true" id="go-chat">Chat</button><button type="button" class="action" id="go-plans">Plans</button><button type="button" class="action" id="go-trial">Free trial</button></div></div>
<div><div class="arena" aria-label="Interactive animated gym mascots">
<div class="toy-wrap"><button type="button" class="toy lifter" id="lifter" aria-label="Cheer for Reppy, the weightlifting toy"><span class="head"><span class="eye l"></span><span class="eye r"></span><span class="mouth"></span></span><span class="torso"></span><span class="arm l"><span class="dumbbell"></span></span><span class="arm r"><span class="dumbbell"></span></span><span class="leg l"></span><span class="leg r"></span></button><div class="toy-name">Reppy</div><div class="toy-count" id="lifter-count">0 cheers</div><div class="toy-talk" id="lifter-talk" aria-live="polite">One more rep!</div></div>
<div class="toy-wrap"><button type="button" class="toy runner" id="runner" aria-label="Cheer for Dash, the running toy"><span class="head"><span class="eye l"></span><span class="eye r"></span><span class="mouth"></span></span><span class="torso"></span><span class="arm l"></span><span class="arm r"></span><span class="leg l"></span><span class="leg r"></span></button><div class="toy-name">Dash</div><div class="toy-count" id="runner-count">0 cheers</div><div class="toy-talk" id="runner-talk" aria-live="polite">Catch me if you can!</div></div>
</div><p class="toy-tip">Tap Reppy or Dash to cheer them on</p></div></section>
<div class="notice">Portfolio demo · Fictional Chandigarh gym · No real bookings or payments</div>
<section id="news"></section><div class="layout">
<section class="card" id="chat-panel" aria-label="Chat">
<div class="headbar"><div class="assistant-id"><div class="assist-icon" aria-hidden="true"></div><div><div class="title">Ask FitPro</div><div class="sub" id="mode">Instant FAQ answers</div></div></div><button class="smallbtn" type="button" id="reset">↻ New chat</button></div>
<div class="history" id="chat" role="log" aria-live="polite" aria-label="Chat messages"></div>
<div class="underchat"><div class="label">Popular questions</div><div class="quick" id="quick"></div><form class="compose" id="ask"><input id="question" aria-label="Your question" maxlength="800" placeholder="Ask about fees, hours…" required autocomplete="off"><button type="submit" class="send" id="send">Send</button></form><label class="ai-control" id="ai-wrap" hidden><input type="checkbox" id="ai"> Optional Groq AI (questions and matched FAQs are sent to Groq; 10 calls/session)</label><p class="chat-note">Demo chat · Keep personal details private.</p></div></section>
<aside class="card details" id="details-panel"><div class="title">Memberships</div><div class="sub">Choose a membership or request a trial.</div>
<div class="tabs" role="tablist" aria-label="Membership options"><button type="button" role="tab" id="tab-plans" aria-controls="plans-pane" aria-selected="true">Memberships</button><button type="button" role="tab" id="tab-trial" aria-controls="trial-pane" aria-selected="false" tabindex="-1">Trial request</button></div>
<section id="plans-pane" role="tabpanel" aria-labelledby="tab-plans"><div class="label">Choose a plan</div><div id="plans"></div><div class="plan-summary" id="plan-summary">Select a plan to continue with an enquiry.</div><button type="button" class="cta" id="continue-plan" disabled>Continue to enquiry →</button><p class="footnote">Illustrative prices only. No payment collected.</p></section>
<section id="trial-pane" role="tabpanel" aria-labelledby="tab-trial" hidden><div class="label">Trial / membership enquiry</div><form id="lead"><label for="person" class="field">Sample name</label><input class="field-input" id="person" value="Demo Member" maxlength="60" required><label for="interest" class="field">Interested in</label><select class="field-input" id="interest"><option>Free trial</option><option>Personal training</option></select><label for="date" class="field">Preferred date</label><input type="date" class="field-input" id="date" required><label for="time" class="field">Preferred time</label><select class="field-input" id="time"><option>Morning</option><option>Afternoon</option><option>Evening</option></select><label class="consent"><input type="checkbox" id="consent" required> I understand this is a simulation and will use fictional details only.</label><button class="cta" type="submit">Create demo enquiry</button><div class="form-error" id="form-error" role="alert"></div></form><div class="result" id="lead-result" hidden role="status"></div><div class="form-tools" id="lead-tools" hidden><button type="button" class="smallbtn" id="export">Download CSV</button><button type="button" class="smallbtn" id="clear-lead">Clear enquiry</button></div><p class="footnote">Demo only: no message sent or real booking made. Your sample enquiry stays in this browser session.</p></section>
</aside>
</div>
<footer class="foot">
<div><strong id="gym-name">FitPro AI</strong><p id="hours"></p><button id="footplans">Memberships</button><button id="foottrial">Trial enquiry</button></div>
<div><strong>Contact us</strong><div id="contacts"></div><button id="owner">Owner login</button></div>
<form id="feedback"><strong>How was your visit?</strong>
<label>Rating<select id="stars" required><option value="">Choose a rating</option><option value="5">5 · Excellent</option><option value="4">4 · Good</option><option value="3">3 · Okay</option><option value="2">2 · Poor</option><option value="1">1 · Very poor</option></select></label>
<label>Feedback<textarea required maxlength="600" rows="2" id="note" placeholder="What could we improve?"></textarea></label>
<small>Stored for the owner. Please leave out personal details.</small>
<button class="cta" id="submit-fb">Send feedback</button><div id="receipt" role="status"></div></form>
<small class="credit">Built by Krish · Demo enquiries do not reserve a slot. AI responses may contain errors.</small></footer>

</main>
<script>
"use strict";
const $=id=>document.getElementById(id);
let ready=false,busy=false,config=null,pending=null,selected=null,lead=null,chatWelcome='',seq=0;
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)').matches;
const post=(type,extra={})=>window.parent.postMessage({isStreamlitMessage:true,type,...extra},'*');
let previousHeight=0;
function fit(){const height=Math.ceil($('shell').getBoundingClientRect().height)+2;if(height!==previousHeight){previousHeight=height;post('streamlit:setFrameHeight',{height})}}
new ResizeObserver(fit).observe($('shell'));window.addEventListener('resize',fit);
function scrollChat(){
 const chat=$('chat');requestAnimationFrame(()=>chat.scrollTo({top:chat.scrollHeight,behavior:reduceMotion?'instant':'smooth'}));
}
function addMessage(message,role='assistant',meta='',typing=false){
 const row=document.createElement('div');row.className='chatrow '+role+(typing?' typing':'');
 if(role==='assistant'){const icon=document.createElement('div');icon.className='avatar';row.append(icon)}
 const body=document.createElement('div');body.className='chatbody';
 const name=document.createElement('div');name.className='chatname';name.textContent=role==='user'?'You':'FitPro assistant';
 const bubble=document.createElement('div');bubble.className='bubble';bubble.textContent=message;
 body.append(name,bubble);if(meta){const source=document.createElement('div');source.className='source';source.textContent=meta;body.append(source)}row.append(body);$('chat').append(row);
 while($('chat').children.length>41)$('chat').firstElementChild.remove();
 scrollChat();return row;
}
function setBusy(value){busy=value;$('owner').disabled=busy||!ready;$('submit-fb').disabled=busy||!ready;$('send').disabled=!ready||busy;$('reset').disabled=busy;$('quick').querySelectorAll('button').forEach(b=>b.disabled=!ready||busy)}
function resetChat(){if(busy)return;$('chat').replaceChildren();addMessage(chatWelcome);$('question').value='';}
function ask(raw){
 const q=String(raw||'').trim().slice(0,800);if(!q||busy||!ready)return;
 $('question').value='';setBusy(true);addMessage(q,'user');const waiting=addMessage('Finding the right information…','assistant','',true);
 const id=Date.now()+'-'+(++seq);
 const timer=setTimeout(()=>{if(pending&&pending.id===id){pending=null;waiting.remove();addMessage('The assistant took too long. Please try again.');setBusy(false);}},45000);
 pending={id,waiting,timer};
 post('streamlit:setComponentValue',{value:{id,question:q,ai:$('ai').checked},dataType:'json'});
}
function view(which){
 document.body.dataset.view=which;
 for(const id of ['chat','plans','trial'])$('go-'+id).setAttribute('aria-pressed',String(which===id));
 document.querySelector('.details>.title').textContent=which==='trial'?'Your enquiry':'Memberships';
 fit();
}
function showTab(which,focus=false){
 view(which);
 const plans=which==='plans';$('plans-pane').hidden=!plans;$('trial-pane').hidden=plans;
 for(const pair of [['tab-plans',plans],['tab-trial',!plans]]){$(pair[0]).setAttribute('aria-selected',String(pair[1]));$(pair[0]).tabIndex=pair[1]?0:-1}
 if(focus&&innerWidth>800)$(plans?'tab-plans':'tab-trial').focus({preventScroll:true});fit();
}
function goTo(id){if(innerWidth<=800)id='go-chat';$(id).scrollIntoView({behavior:reduceMotion?'auto':'smooth',block:'start'});}
function choosePlan(plan){selected=plan;
 document.querySelectorAll('.plan').forEach(b=>{const chosen=b.dataset.plan===plan.name;b.classList.toggle('selected',chosen);b.setAttribute('aria-pressed',String(chosen));b.querySelector('.check').textContent=chosen?'✓':''});
 $('plan-summary').textContent=plan.name+' membership selected · '+plan.price+' · '+plan.detail;
 $('continue-plan').disabled=false;$('interest').value=plan.name+' membership';fit();
}
function initialize(b){
 config=b;chatWelcome=b.welcome;resetChat();
 for(const p of b.plans){const option=document.createElement('option');option.value=p.name+' membership';option.textContent=option.value;$('interest').append(option);
  const card=document.createElement('button');card.type='button';card.className='plan';card.dataset.plan=p.name;card.setAttribute('aria-pressed','false');
  const info=document.createElement('div'),name=document.createElement('div'),detail=document.createElement('div'),check=document.createElement('span'),price=document.createElement('div');
  name.className='planname';check.className='check';check.setAttribute('aria-hidden','true');name.append(check,document.createTextNode(p.name));detail.className='plandetail';detail.textContent=p.detail;info.append(name,detail);price.className='planprice';price.textContent=p.price;card.append(info,price);card.addEventListener('click',()=>choosePlan(p));$('plans').append(card)
 }
 b.suggestions.forEach(q=>{const btn=document.createElement('button');btn.type='button';btn.textContent=({'Membership fees?':'Membership fees','Gym timings?':'Opening hours','Book a free trial':'Free trial','Personal training?':'Personal training'})[q]||q;btn.addEventListener('click',()=>ask(q));$('quick').append(btn)});
 ready=true;$('connection').textContent='Gym demo';setBusy(false);fit()
}
window.addEventListener('message',event=>{
 if(event.source!==window.parent||event.data?.type!=='streamlit:render')return;
 const args=event.data.args||{};
 $('owner').style.display=args.owner_view?'':'none';
 $('owner').textContent='Owner dashboard';
 if(args.owner_view) $('clock').style.display='none';
 if(Number.isFinite(args.remaining)){
   clearInterval(window.demoTick);
   const deadline=Date.now()+args.remaining;
   function tick(){
     const left=Math.ceil((deadline-Date.now())/1000);
     if(left<=0){
       clearInterval(window.demoTick);
       $('shell').textContent='Demo ended. Ask Krish for a new invitation.';
       return;
     }
     if($('clock')) $('clock').textContent='Private demo   •   '+Math.floor(left/60)+'m '+String(left%60).padStart(2,'0')+'s remaining';
   }
   window.demoTick=setInterval(tick,500);
   tick();
 }
 if(!ready&&args.business)initialize(args.business);
 if(args.business)refresh(args.business);
 if(fbId&&args.response?.id===fbId){
 fbId=null;setBusy(false);
 if(args.response.saved){$('feedback').reset();$('receipt').textContent='Thank you! Your feedback was saved.'}
 else $('receipt').textContent=args.response.error||'Unable to save feedback.';
 }
 $('ai-wrap').hidden=!args.ai_available;
 if(!args.ai_available)$('ai').checked=false;
 $('mode').textContent=$('ai').checked?'Optional AI mode':'Instant FAQ answers';
 if(pending&&args.response&&args.response.id===pending.id){const p=pending;pending=null;clearTimeout(p.timer);p.waiting.remove();
 const r=args.response.result;if(r){addMessage(r.answer,'assistant',r.sources?.length?r.mode+' · Sources: '+r.sources.map(s=>s.id+' '+s.title).join(' | '):'')}else addMessage('Unable to answer just now. Please try again.');
 setBusy(false);scrollChat();if(document.body.dataset.view==='chat'&&innerWidth>800)$('question').focus({preventScroll:true});
 }fit()
});
$('ask').addEventListener('submit',e=>{e.preventDefault();ask($('question').value)});
$('reset').addEventListener('click',resetChat);
$('ai').addEventListener('change',()=>{$('mode').textContent=$('ai').checked?'Optional AI mode':'Instant FAQ answers'});
$('go-chat').addEventListener('click',()=>{view('chat');scrollChat();goTo('chat-panel');if(innerWidth>800)$('question').focus({preventScroll:true})});
$('go-plans').addEventListener('click',()=>{showTab('plans',true);goTo('details-panel')});
$('go-trial').addEventListener('click',()=>{showTab('trial',true);$('interest').value='Free trial';goTo('details-panel');if(innerWidth>800)$('person').focus({preventScroll:true})});
$('tab-plans').addEventListener('click',()=>showTab('plans'));$('tab-trial').addEventListener('click',()=>showTab('trial'));
for(const tab of ['tab-plans','tab-trial'])$(tab).addEventListener('keydown',e=>{if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){e.preventDefault();showTab(e.key==='Home'?'plans':e.key==='End'?'trial':tab==='tab-plans'?'trial':'plans',true)}});
$('continue-plan').addEventListener('click',()=>{if(selected){$('interest').value=selected.name+' membership';showTab('trial',true);goTo('details-panel');if(innerWidth>800)$('person').focus({preventScroll:true})}});
function localDate(d){return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}
const today=new Date(),maxDay=new Date();maxDay.setDate(maxDay.getDate()+60);$('date').min=localDate(today);$('date').max=localDate(maxDay);$('date').value=localDate(today);
$('lead').addEventListener('submit',e=>{e.preventDefault();const name=$('person').value.trim();if(!name||!$('consent').checked){$('form-error').textContent='Please use a fictional name and confirm the notice.';return}
 $('form-error').textContent='';lead=[name,$('interest').value,$('date').value,$('time').value,'DEMO ONLY - NOT SENT'];$('lead-result').textContent='Demo enquiry prepared for '+name+' · '+lead[1]+'. No booking or message was sent.';$('lead-result').hidden=false;$('lead-tools').hidden=false;fit()});
function csvCell(s){s=String(s);if(/^[\s]*[=+@-]/.test(s)||/^[\t\r\n]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'}
$('export').addEventListener('click',()=>{if(!lead)return;const csv='\ufeffsample_name,interest,preferred_date,preferred_time,status\r\n'+lead.map(csvCell).join(',')+'\r\n';const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='fitpro_demo_lead.csv';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1500)});
$('clear-lead').addEventListener('click',()=>{lead=null;$('lead-result').hidden=true;$('lead-tools').hidden=true;fit()});
const toys=[{id:'lifter',lines:['One more rep!','My dumbbells are jealous!','Okay, spot me bro!','Gains unlocked!','I lift pixels, not excuses.']},{id:'runner',lines:['Catch me if you can!','Too fast for my shoes!','Cardio? More like party-o!','Zoom mode activated!','Tiny legs, big dreams!']}];
for(const t of toys){const el=$(t.id);let count=0;el.addEventListener('pointermove',e=>{const r=el.getBoundingClientRect();const x=(e.clientX-r.x-r.width/2)/(r.width/2),y=(e.clientY-r.y-r.height/2)/(r.height/2);el.style.setProperty('--lookx',Math.max(-2,Math.min(2,x*2))+'px');el.style.setProperty('--looky',Math.max(-2,Math.min(2,y*2))+'px');el.style.setProperty('--tilt',Math.max(-7,Math.min(7,x*7))+'deg')});el.addEventListener('pointerleave',()=>{el.style.setProperty('--lookx','0px');el.style.setProperty('--looky','0px');el.style.setProperty('--tilt','0deg')});el.addEventListener('click',()=>{count++;$(t.id+'-count').textContent=count+' cheer'+(count===1?'':'s');$(t.id+'-talk').textContent=t.lines[count%t.lines.length];el.classList.remove('hit');void el.offsetWidth;el.classList.add('hit');fit()});el.addEventListener('animationend',e=>{if(e.animationName==='boing')el.classList.remove('hit')})}
function field(parent,tag,value){const el=document.createElement(tag);el.textContent=value;parent.append(el);return el}
function refresh(b){
 $('gym-name').textContent=b.name;$('hours').textContent=b.hours;document.querySelector('.brand strong').textContent=b.name;
 if(JSON.stringify(b)===window.lastBusiness)return;window.lastBusiness=JSON.stringify(b);const c=$('contacts');c.replaceChildren();
 if(b.phone)field(c,'a',b.phone).href='tel:'+b.phone.replace(/[^+0-9]/g,'');
 if(b.email)field(c,'a',b.email).href='mailto:'+b.email;
 if(b.address)field(c,'p',b.address);
 if(!c.children.length)field(c,'p','Contact details coming soon.');
 $('news').replaceChildren();
 for(const n of b.posts){
 const box=field($('news'),'article','');box.className=n.kind.toLowerCase();
 field(box,'small',n.kind.toUpperCase()+'  /  '+n.start+' – '+n.end+' IST');field(box,'h2',n.title);field(box,'p',n.body)
 }
 b.plans.forEach((p,i)=>{Object.assign(config.plans[i],p);$('plans').children[i].querySelector('.planprice').textContent=p.price});
 if(selected)$('plan-summary').textContent=selected.name+' membership selected · '+selected.price+' · '+selected.detail;
 fit()
}
$('footplans').onclick=()=>$('go-plans').click();$('foottrial').onclick=()=>$('go-trial').click();
function newID(){
 const b=crypto.getRandomValues(new Uint8Array(16));
 b[6]=(b[6]&15)|64;b[8]=(b[8]&63)|128;
 return Array.from(b,v=>v.toString(16).padStart(2,'0')).join('');
}
let fbId=null;
function sendAction(payload){post('streamlit:setComponentValue',{value:payload,dataType:'json'})}
$('owner').onclick=()=>{if(!busy&&!fbId)sendAction({action:'owner',id:newID()})};
$('feedback').onsubmit=e=>{
 e.preventDefault();if(busy||fbId)return;
 const note=$('note').value.trim();if(!note){$('receipt').textContent='Enter a comment.';return}
 fbId=newID();$('submit-fb').disabled=true;$('receipt').textContent='Sending…';setBusy(true);
 sendAction({id:fbId,action:'feedback',rating:Number($('stars').value),note});
 const sent=fbId;setTimeout(()=>{if(sent===fbId){fbId=null;setBusy(false);$('receipt').textContent='Unable to confirm delivery. Check your connection.'}},20000)
}

matchMedia('(max-width:800px)').addEventListener('change',()=>{view(document.body.dataset.view);scrollChat()});
$('interest').onchange=()=>{const p=config.plans.find(p=>p.name+' membership'===$('interest').value);if(p)choosePlan(p)};
setBusy(false);post('streamlit:componentReady',{apiVersion:1});fit();
</script>
</body>
</html>"""

# A stable custom component name/key preserves the browser chat across Streamlit reruns.
# The entire frontend is embedded in this single file; no extra web/index.html required.
@st.cache_resource
def component_dir(html):
    directory = Path(tempfile.mkdtemp(prefix="fitpro_ui_"))
    (directory / "index.html").write_text(html, encoding="utf-8")
    for font in (Path(__file__).parent / "assets").glob("*.woff2"):
        shutil.copyfile(font,directory/font.name)
    return str(directory)

def hide_chrome():
    st.markdown("""<style>
[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stSidebar"],#MainMenu,footer{display:none!important}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:#f0f3f8!important}
[data-testid="stMainBlockContainer"],.block-container{max-width:none!important;width:100%!important;padding:0!important}
[data-testid="stVerticalBlock"]{gap:0!important}
iframe{display:block;border:0!important;width:100%!important}
</style>""", unsafe_allow_html=True)

chat_component = components.declare_component(
    "fitpro_interactive_" + hashlib.sha256(HTML.encode()).hexdigest()[:12],
    path=component_dir(HTML),
)
from club import Store,public,facts
from dashboard import dashboard
import time,uuid

@st.cache_resource
def storage(url):
    return Store(url)

try:
    store=storage(secret('DATABASE_URL'))
    business=public(store.read()[1])
except Exception:
    st.error('Storage unavailable. Check the database settings and restart the app.')
    st.stop()

import secrets
from datetime import datetime,timezone,timedelta
from urllib.parse import urlsplit

IST = timezone(timedelta(hours=5, minutes=30))

def stamp(ts):
    return datetime.fromtimestamp(ts, IST).strftime('%d %b, %I:%M %p IST')

def fingerprint(key):
    return hashlib.sha256(key.encode()).hexdigest()

def demo_admin():
    with st.expander("Demo links · Create or revoke", expanded=True):
        st.caption("Each link has one shared timer. Start within 48 hours. Anyone with the link can use the remaining time.")
        if not store.url:
            st.caption("Local SQLite storage • links may stop working if the cloud disk resets.")
        base = secret("DEMO_BASE_URL") or getattr(st.context, "url", "")
        if not base or "localhost" in base or "127.0.0.1" in base:
            st.caption("For remote clients, use the public address of this deployment.")
        with st.form("issue"):
            url = st.text_input("Public app URL", base.split('?')[0].split('#')[0])
            label = st.text_input("Client or gym", placeholder="TNT Gyms", max_chars=70).strip()
            minutes = st.selectbox("Access after Start demo", [15,30,60,120,1440], index=1,
                                   format_func=lambda m: "24 hours" if m==1440 else f"{m} minutes")
            issue = st.form_submit_button("Create link", type="primary")
        if issue:
            try:
                parsed=urlsplit(url.strip())
                valid=parsed.hostname and (parsed.scheme=="https" or
                    (parsed.scheme=="http" and parsed.hostname in ("localhost","127.0.0.1"))) and not parsed.username
            except ValueError:
                valid=False
            if not label or not valid:
                st.error("Enter a gym name and the HTTPS address of this app.")
            else:
                key=secrets.token_urlsafe(32)
                link=url.strip().split('?')[0].split('#')[0].rstrip('/')+'/?demo='+key
                with store.db() as run:
                    run('INSERT INTO fitpro_passes (id,label,seconds,deadline) VALUES (?,?,?,?)',
                        (fingerprint(key),label,minutes*60,int(time.time())+172800))
                st.success("Copy this private link now. Opening it is safe. Pressing Start demo starts the timer.")
                st.code(link,language=None)
        with store.db() as run:
            rows=run('SELECT id,label,seconds,deadline,expires FROM fitpro_passes ORDER BY deadline DESC').fetchall()
        for pid,name,seconds,due,end in rows:
            if (end or due)<=time.time():
                continue
            st.text(name+" · "+str(seconds//60)+" min")
            st.caption(("Expires " if end else "Start by ")+stamp(end or due))
            if st.button("Revoke", key="revoke_"+pid):
                with store.db() as run:
                    run('DELETE FROM fitpro_passes WHERE id=?',(pid,))
                st.rerun()

def lookup(pid, start=False):
    with store.db() as run:
        if start:
            # Atomic first activation. Refreshing or sharing never extends the deadline.
            now=int(time.time())
            run('UPDATE fitpro_passes SET expires=?+seconds WHERE id=? AND expires IS NULL AND deadline>?',
                (now,pid,now))
        return run('SELECT seconds,deadline,expires FROM fitpro_passes WHERE id=?',(pid,)).fetchone()

def locked(message):
    st.title("FitPro · Private demo")
    st.info(message)
    st.stop()

@st.fragment(run_every=10)
def monitor(pid):
    try:
        row=lookup(pid)
    except Exception:
        row=None
    if not row or not row[2] or row[2]<=time.time():
        st.rerun(scope="app")

s=st.session_state
with store.db() as run:
    run('CREATE TABLE IF NOT EXISTS fitpro_passes (id TEXT PRIMARY KEY,label TEXT,seconds INTEGER,deadline BIGINT,expires BIGINT)')
    now=int(time.time())
    run('DELETE FROM fitpro_passes WHERE COALESCE(expires,deadline)<=?',(now,))
@st.fragment(run_every=30)
def owner_timeout():
    if time.time()-s.get("seen",0)>1800:
        st.rerun(scope="app")

def show_gym():
    st.query_params.clear()

def show_dashboard():
    st.query_params.from_dict({"page":"owner"})

def sign_out():
    s.clear()
    st.query_params.clear()

# An invitation is always treated as a visitor request, even on an owner device.
owner_view = "demo" not in st.query_params
if owner_view:
    user, hashed = secret("OWNER_USER"), secret("OWNER_HASH")
    expected = hashlib.sha256((user+"|"+hashed).encode()).digest()
    signed_in = bool(user and hashed and s.get("auth")==expected
                     and time.time()-s.get("seen",0)<=1800)
    if not signed_in:
        s.pop("auth",None)
        dashboard(store,user,hashed)
        st.stop()
    s.seen=time.time()
    owner_timeout()
    if st.query_params.get("page")=="owner":
        st.button("Open chatbot",on_click=show_gym,type="primary",use_container_width=True)
        demo_admin()
        dashboard(store,user,hashed)
        st.stop()
    pid="owner"
    end=None
else:
    s.pop("auth",None)
    token=st.query_params.get("demo","")
    pid=fingerprint(token)
    row=lookup(pid) if len(token)==43 else None
    if not row or (row[2] or row[1])<=time.time():
        locked("This link has expired or is unavailable. Ask Krish for a new demo link.")
    if not row[2]:
        st.title("FitPro · Gym assistant")
        st.write(f"Your {row[0]//60}-minute demo starts when you press the button below.")
        st.caption("Start by "+stamp(row[1])+". Reopening the link won't restart the timer.")
        if st.button("Start demo",type="primary"):
            lookup(pid,True)
            st.rerun()
        st.stop()
    end=row[2]
    monitor(pid)
if s.get("pass_id")!=pid:
    s.pop("response",None)
    s.pass_id=pid

hide_chrome()
if owner_view:
    left,right=st.columns([2,1])
    left.button("Owner dashboard",on_click=show_dashboard,type="primary",use_container_width=True)
    right.button("Sign out",on_click=sign_out,use_container_width=True)
key=secret('GROQ_API_KEY')
model=secret('GROQ_MODEL',DEFAULT_MODEL)
request=chat_component(owner_view=owner_view,remaining=None if owner_view else max(0,int((end-time.time())*1000)),business=business,response=s.get('response'),ai_available=bool(key),key='fitpro_interactive_ui_'+pid,default=None)
if isinstance(request,dict):
    rid=request.get('id')
    if isinstance(rid,str) and 0<len(rid)<=80 and rid!=s.get('response',{}).get('id'):
        response={'id':rid}
        action=request.get('action','chat')
        if action=='owner' and owner_view:
            s.response=response
            st.query_params['page']='owner'
            st.rerun()
        elif action=='feedback':
            if time.time()-s.get('last_feedback',0)<30:
                response['error']='Please wait 30 seconds before sending more feedback.'
            else:
                try:
                    store.add(str(uuid.UUID(rid)),request.get('rating'),request.get('note'))
                    s.last_feedback=time.time()
                    response['saved']=True
                except Exception:
                    response['error']='Feedback could not be saved. Please check your entry or try later.'
        else:
            q=request.get('question')
            if isinstance(q,str) and q.strip() and len(q)<=800:
                use_key=key if request.get('ai') is True and s.get('calls',0)<10 else ''
                if use_key: s.calls=s.get('calls',0)+1
                response['result']=reply(q,key=use_key,model=model,knowledge=facts(business))
            else: response['error']='Invalid question'
        s.response=response
        st.rerun()


