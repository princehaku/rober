# 横梁背贴相机的外观预览

![60与40等比例对照](compare_60_40.png)

左图为60 mm柱身假设和V11原相机架，右图为40 mm柱身假设，相机改贴前横梁。两车同角度、同正交比例、同地面基准，车斗和雷达降低20 mm。40图已删除相机脚、斜臂、底托及其位置紧固件，未添加支撑件。

![40版前横梁背贴分解](lower_40.png)

灰色为实际底座网格截出的前横梁，X71..87，40图高度Z40..50。黑色相机沿+X额外拉开45 mm，虚线表示对齐，实际预览装配背面为X88。

绿色为两片 **22×8×1 mm** 胶层预算，位于X87..88，Y−28..−6与6..28，Z41..49。中央12 mm仅为空胶区，**相机背后1 mm间隙不能当接头通道**。相机中心Z45，本体采用原30×64×40占位预算。照片相机的后夹、凸出件、是否可形成平背及出线位置均未确认，胶强度、实物接触面和贴合方式尚未验证。

已有60 mm柱也可看同一背贴方向，在[preview.scad](preview.scad)中设置 `preview_mode="direct60"`。其相机中心为Z65，比40背贴版高20 mm。无需先买短柱才能查看这个方案。

三个入口：`compare`为60原架/40背贴对照，`detail`为40背贴分解，`direct60`为60背贴整车。两版长线、绑带及真实相机接头均隐藏，走线待重排。现有铜柱是否叠接、下端固定及真实相机尺寸仍待确认。

本轮只做概念外观，没有制造STL、切片、打印任务或版本发布。不能据此认定可打印、可承载或不翻车。V11及更早文件保持原样。

复现示例：

```powershell
E:/rober/tools/openscad/openscad.com --preview --projection=o --imgsize=1700,1000 -D 'preview_mode="compare"' -D '$vpt=[0,0,55]' -D '$vpr=[70,0,35]' -D '$vpd=1500' -o docs/hardware/cad/m3_40_preview/compare_60_40.png docs/hardware/cad/m3_40_preview/preview.scad
E:/rober/tools/openscad/openscad.com --preview --projection=o --imgsize=1400,950 -D 'preview_mode="detail"' -D '$vpt=[117,0,45]' -D '$vpr=[55,0,35]' -D '$vpd=310' -o docs/hardware/cad/m3_40_preview/lower_40.png docs/hardware/cad/m3_40_preview/preview.scad
```

依据为[本地厂家资料入口](../../../vendor/VENDOR_INDEX.md)、[V11铜柱规格记录](../x2d_m3_posts_v11/POST_REFERENCE.md)、V11实际底座STL及V10接口预算。实际网格18条非边界X向射线确认胶片区域前面为X87，名义背贴面有依据。原V8已移除前鼻中央细横连，预览未额外改主框。
