/* Số liệu thuế, bảo hiểm, giá điện, phí xe nằm trong đối tượng T bên dưới. Cập nhật tại đây khi luật đổi. */
const $=s=>document.querySelector(s),vnd=n=>Math.round(n).toLocaleString('vi-VN')+' ₫';
const big=(l,v)=>`<div class="big">${l}<b>${v}</b></div>`,tb=r=>`<div class="c"><table>${r.map(x=>`<tr><td>${x[0]}</td><td>${x[1]}</td></tr>`).join('')}</table></div>`;
const today=new Date(),iso=new Date(today-today.getTimezoneOffset()*6e4).toISOString().slice(0,10);
/* Âm lịch Việt Nam (thuật toán Hồ Ngọc Đức, múi giờ +7) */
const I=Math.floor,R=Math.PI/180;
function jd(d,m,y){const a=I((14-m)/12),Y=y+4800-a,M=m+12*a-3;return d+I((153*M+2)/5)+365*Y+I(Y/4)-I(Y/100)+I(Y/400)-32045}
function moon(k){const T=k/1236.85,T2=T*T,T3=T2*T,M=(359.2242+29.10535608*k-.0000333*T2-.00000347*T3)*R,P=(306.0253+385.81691806*k+.0107306*T2+.00001236*T3)*R,F=(21.2964+390.67050646*k-.0016528*T2-.00000239*T3)*R;
let j=2415020.75933+29.53058868*k+.0001178*T2-.000000155*T3+.00033*Math.sin((166.56+132.87*T-.009173*T2)*R);
const s=Math.sin;j+=(.1734-.000393*T)*s(M)+.0021*s(2*M)-.4068*s(P)+.0161*s(2*P)-.0004*s(3*P)+.0104*s(2*F)-.0051*s(M+P)-.0074*s(M-P)+.0004*s(2*F+M)-.0004*s(2*F-M)-.0006*s(2*F+P)+.001*s(2*F-P)+.0005*s(2*P+M);
j-=T<-11?.001+.000839*T+.0002261*T2-.00000845*T3-.000000081*T*T3:-.000278+.000265*T+.000262*T2;return I(j+.5+7/24)}
function sun(n){const T=(n-.5-7/24-2451545)/36525,T2=T*T,M=(357.5291+35999.0503*T-.0001559*T2-.00000048*T*T2)*R;
let L=(280.46645+36000.76983*T+.0003032*T2+(1.9146-.004817*T-.000014*T2)*Math.sin(M)+(.019993-.000101*T)*Math.sin(2*M)+.00029*Math.sin(3*M))%360;return I((L+360)%360/30)}
function m11(y){const k=I((jd(31,12,y)-2415021)/29.530588853);let n=moon(k);return sun(n)>=9?moon(k-1):n}
function lunar(d,m,y){const n=jd(d,m,y),k=I((n-2415021.076998695)/29.530588853);let s=moon(k+1);if(s>n)s=moon(k);
let a=m11(y),b=a,ly=y;if(a>=s)a=m11(y-1);else{ly=y+1;b=m11(y+1)}
const diff=I((s-a)/29);let month=diff+11,leap=false;
if(b-a>365){const k0=I((a-2415021.076998695)/29.530588853+.5);let i=1,last,arc=sun(moon(k0+1));do{last=arc;i++;arc=sun(moon(k0+i))}while(arc!=last&&i<14);const off=i-1;if(diff>=off){month=diff+10;leap=diff==off}}
if(month>12)month-=12;if(month>=11&&diff<4)ly--;return{d:n-s+1,m:month,y:ly,leap,jd:n}}
const can=['Giáp','Ất','Bính','Đinh','Mậu','Kỷ','Canh','Tân','Nhâm','Quý'],chi=['Tý','Sửu','Dần','Mão','Thìn','Tỵ','Ngọ','Mùi','Thân','Dậu','Tuất','Hợi'];
const num=(n,l,v)=>[n,l,v],sel=(n,l,o)=>[n,l,o,1];
const T={
luong:{t:'Lương thực nhận',f:[num('g','Lương Gross/tháng',30000000),num('p','Số người phụ thuộc',0),sel('v','Vùng lương tối thiểu',[[5310000,'Vùng I'],[4730000,'Vùng II'],[4140000,'Vùng III'],[3700000,'Vùng IV']])],
r({g,p,v}){const a=Math.min(g,50600000),bh=a*.095+Math.min(g,20*v)*.01,tt=Math.max(0,g-bh-15500000-p*6200000);let tax=0,prev=0;for(const[c,r]of[[1e7,.05],[3e7,.1],[6e7,.2],[1e8,.3],[1/0,.35]]){tax+=Math.max(0,Math.min(tt,c)-prev)*r;prev=c}
return big('Lương Net',vnd(g-bh-tax))+tb([['BHXH, BHYT, BHTN',vnd(bh)],['Thu nhập tính thuế',vnd(tt)],['Thuế TNCN',vnd(tax)]])},n:'Biểu thuế 5 bậc, giảm trừ 15,5 triệu và 6,2 triệu/người phụ thuộc. Giả định đóng bảo hiểm trên toàn bộ lương.'},
tangca:{t:'Lương tăng ca',f:[num('l','Lương tháng',10000000),num('c','Ngày công chuẩn',26),num('a','Giờ ngày thường',10),num('b','Giờ ngày nghỉ tuần',8),num('d','Giờ ngày lễ, Tết',0)],
r({l,c,a,b,d}){const h=l/(c||26)/8,x=h*1.5*a,y=h*2*b,z=h*3*d;return big('Tiền tăng ca',vnd(x+y+z))+tb([['Đơn giá giờ',vnd(h)],['Ngày thường 150%',vnd(x)],['Ngày nghỉ 200%',vnd(y)],['Lễ, Tết 300%',vnd(z)]])},n:'Tính giờ làm thêm ban ngày. Ngày lễ: tiền 300% chưa gồm lương ngày lễ. Làm đêm có hệ số cao hơn.'},
dien:{t:'Tiền điện',f:[num('k','Số kWh trong tháng',250),num('h','Số hộ dùng chung công tơ',1),num('v','Thuế VAT (%)',8)],
r({k,h,v}){let s=0,prev=0;const rows=[];[[100,1901],[200,2289],[400,2894],[700,3456],[1/0,3844]].forEach(([c,p],i)=>{const top=c*Math.max(1,h),q=Math.max(0,Math.min(k,top)-prev);prev=top;if(q){s+=q*p;rows.push([`Bậc ${i+1}: ${q} kWh × ${p}`,vnd(q*p)])}});return big('Tổng phải trả',vnd(s*(1+v/100)))+tb([...rows,['VAT',vnd(s*v/100)]])},n:'Giá sinh hoạt 5 bậc từ 1/11/2026. Kiểm tra mức VAT trên hoá đơn của bạn.'},
le:{t:'Ngày nghỉ lễ 2027',f:[],r(){return tb([['Tết Dương lịch','2027-01-01','1–3/1'],['Tết Đinh Mùi','2027-02-04','4–10/2'],['Giỗ Tổ Hùng Vương','2027-04-16','16–18/4'],['30/4 và 1/5','2027-04-30','30/4–3/5'],['Thương binh, liệt sĩ','2027-07-27','27/7'],['Quốc khánh','2027-09-02','2–5/9'],['Ngày Văn hoá Việt Nam','2027-11-24','24/11']].map(([n,d,s])=>{const c=Math.round((new Date(d)-new Date(iso))/864e5);return[`${n}<br><small>${s}</small>`,c>0?`còn ${c} ngày`:'đã đến']}))},n:'Lịch theo khối công chức, gồm cuối tuần và nghỉ bù. Doanh nghiệp có thể chọn ngày khác cho Tết và Quốc khánh.'},
vay:{t:'Khoản vay',f:[num('p','Số tiền vay',500000000),num('r','Lãi suất %/năm',10),num('n','Số tháng',120),sel('k','Cách trả',[[0,'Dư nợ giảm dần'],[1,'Trả đều hàng tháng']])],
r({p,r,n,k}){n=Math.max(1,I(n));const i=r/1200;const A=i?p*i/(1-(1+i)**-n):p/n,first=k==1?A:p/n+p*i,total=k==1?A*n:p+p*i*(n+1)/2;return big(k==1?'Trả mỗi tháng':'Tháng đầu phải trả',vnd(first))+tb([['Tổng lãi',vnd(total-p)],['Tổng gốc và lãi',vnd(total)]])},n:'Giả định lãi suất không đổi và chưa gồm phí.'},
xe:{t:'Chi phí mua ô tô',f:[num('g','Giá xe',600000000),num('t','Lệ phí trước bạ (%)',12),num('b','Phí biển số',20000000),num('d','Phí đường bộ 1 năm',1560000),num('k','Đăng kiểm, bảo hiểm bắt buộc',850000)],
r({g,t,b,d,k}){return big('Giá lăn bánh ước tính',vnd(g*(1+t/100)+b+d+k))+tb([['Giá xe',vnd(g)],['Trước bạ',vnd(g*t/100)],['Phí khác',vnd(b+d+k)]])},n:'Mức phí mặc định chỉ là gợi ý cho xe con dưới 6 chỗ. Phí thay đổi theo địa phương và loại xe, hãy sửa theo mức nơi bạn đăng ký.'},
amlich:{t:'Lịch âm',f:[['d','Chọn ngày dương',iso,2]],r({d}){if(!d)return'';const[y,m,n]=d.split('-').map(Number),l=lunar(n,m,y);return big('Âm lịch',`${l.d}/${l.m}${l.leap?' nhuận':''}/${l.y}`)+tb([['Năm',can[(l.y+6)%10]+' '+chi[(l.y+8)%12]],['Ngày',can[(l.jd+9)%10]+' '+chi[(l.jd+1)%12]]])},n:'Tính theo múi giờ Việt Nam.'}};
function show(){const key=document.body.dataset.tool;if(!key||!T[key])return;const x=T[key],f=$('#form');
f.hidden=!x.f.length;f.innerHTML=x.f.map(([n,l,v,k])=>`<label>${l}${k==1?`<select name="${n}">${v.map(o=>`<option value="${o[0]}">${o[1]}</option>`).join('')}</select>`:k==2?`<input type="date" name="${n}" value="${v}">`:`<input name="${n}" inputmode="decimal" value="${v.toLocaleString('vi-VN')}">`}</label>`).join('');
$('#note').textContent=x.n;
const run=()=>{const a={};x.f.forEach(([n,,,k])=>{const s=f.elements[n].value;a[n]=k==2?s:k==1?+s:Math.max(0,parseFloat(s.replace(/\./g,'').replace(',','.'))||0)});$('#out').innerHTML=x.r(a)};
f.oninput=run;run()}
show();