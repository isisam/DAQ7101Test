from libdaq2.libdaq2 import *
import sys
import time

# IEPE ADC的使用范例
def IEPE_ADC_Example(device_daq7101:DAQ7101):
    # 设置ADC量程，支持4种量程,每个通道可以独立设置不同的量程，但是一次需要设置完所有通道的量程,
    RANG_N10V_P10V=0 #±10V
    RANG_N5V_P5V =1 #±5V
    RANG_N2V_P2V =2 #±2V
    RANG_N1V_P1V =3 #±1V

    ch_num=2 #DAQ7101是2通道
    adc_ranges=[]
    for i in range(0,ch_num):
        adc_ranges.append(RANG_N10V_P10V) #
    device_daq7101.ADC.set_propertyIntArrary(b"InputRange",adc_ranges)

    #单次采样使用方法
    device_daq7101.ADC.set_propertyString(b"SampleMode",b"OneShot") #设置单次采样模式
    device_daq7101.ADC.set_propertyInt(b"Channels",ch_num) #设置使能的通道数
    device_daq7101.ADC.sync_channelsetting() #同步采集卡和libdaq的配置,必须要在设置完所有ADC通道参数后调用
    value=device_daq7101.ADC.single_Sample(ch_num)
    print("IEPE ADC Single sample result:")
    for i in range(0,ch_num):
        print("CH:{}, value:{:.6}".format(i,value[i]))

    #连续采样使用方法
    device_daq7101.ADC.set_propertyString(b"SampleMode",b"Continuous")#设置连续采样模式
    device_daq7101.ADC.set_propertyInt(b"Channels",ch_num) #设置使用的通道数
    #设置采样频率 DAQ-7101支持以下采样率，200,500,1000,2000,2560,4000,5120,8000,10240,16000,21333,32000,42667,64000, 85333,128000
    device_daq7101.ADC.set_propertyInt(b"Frequency",21333);#采样频率设置为21333
    device_daq7101.ADC.set_propertyInt(b"Cycles",0);#设置采样次数，0为连续不间断采样
    device_daq7101.ADC.set_propertyInt(b"Channels",ch_num);#设置使用的通道数

    device_daq7101.ADC.sync_channelsetting() #同步采集卡和libdaq的配置,必须要在设置完所有ADC通道参数后,开始采样之前调用
    device_daq7101.ADC.clear_buffer()#开始采样前，清除缓冲区数据
    device_daq7101.ADC.send_command(b"StartTask")#启动采样任务
    device_daq7101.ADC.send_command(b"SoftTrigger")#发送软触发信号, 如果触发源设置为硬件触发, 不需要调用

    datalen=ch_num*5 #读取数据量，2个通道, 每通道读5个
    timout=1000 #超时时间
    result=device_daq7101.ADC.read_analog_sync(datalen,timout)

    device_daq7101.ADC.send_command(b"Stop") #暂停ADC采样
    device_daq7101.ADC.send_command(b"StopTask")#终止采样任务

    print("IEPE ADC Continuous sample result:")
    for ch_index in range(0,ch_num):
        ch_data=device_daq7101.ADC.extractChannelData(result,ch_num,ch_index)
        sys.stdout.write("ch_%02d: " % (ch_index))
        for data in ch_data :
            sys.stdout.write("%2.6f " % (data))
        print("")

if __name__ == '__main__':
    libdaq2_init() #初始化libdaq库

    version=libdaq2_get_version() # 获取dll库的版本，可选
    print("dll verson:{}.{}.{},{}".format(version.major_ver,version.minor_ver,version.micro_ver,version.desc_str))

    device_count=libdaq2_device_get_count() # 获取扫描到的采集卡设备数量
    if(device_count==0):
        print("Error! no device attached to PC")
        exit()

    print("detect {} device attached to PC".format(device_count))

    device_sn   = libdaq2_device_get_sn(0) # 默认获取第一个设备的sn号, 也可以直接读取采集卡标签上的SN号
    device_daq7101 = DAQ7101(device_sn) #用采集卡的SN号,构造 DAQ7100 采集卡设备对象
    device_daq7101.device_open() #打开设备
    device_model=device_daq7101.device_get_model() #获取采集卡型号
    device_name =device_daq7101.device_get_name() #获取采集卡名称
    print("device sn:{},name:{},model:{}".format(device_sn,device_name,device_model))
    dev_version=device_daq7101.device_get_version()
    print("device bom:{},pcb:{},fw_ver:{},buildTime:{}".format(dev_version.bom_ver,dev_version.pcb_ver,dev_version.fw_ver_str,dev_version.fw_BuildTime))

    IEPE_ADC_Example(device_daq7101) #IEPE ADC的使用范例

    libdaq2_exit() #退出python 程序前需要必须要调用
