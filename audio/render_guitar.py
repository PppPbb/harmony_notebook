import ctypes as c, numpy as np, wave, sys
f=c.CDLL('libfluidsynth.so.3')
def bind(name, restype, *args):
 fn=getattr(f,name);fn.restype=restype;fn.argtypes=args;return fn
P=c.c_void_p; I=c.c_int
settings=bind('new_fluid_settings',P)()
bind('fluid_settings_setnum',I,P,c.c_char_p,c.c_double)(settings,b'synth.sample-rate',44100)
bind('fluid_settings_setnum',I,P,c.c_char_p,c.c_double)(settings,b'synth.gain',.7)
bind('fluid_settings_setint',I,P,c.c_char_p,I)(settings,b'synth.reverb.active',0)
bind('fluid_settings_setint',I,P,c.c_char_p,I)(settings,b'synth.chorus.active',0)
s=bind('new_fluid_synth',P,P)(settings)
sid=bind('fluid_synth_sfload',I,P,c.c_char_p,I)(s,b'TimGM6mb.sf2',1)
assert sid>=0
assert bind('fluid_synth_program_select',I,P,I,I,I,I)(s,0,sid,0,25)==0
on=bind('fluid_synth_noteon',I,P,I,I,I); off=bind('fluid_synth_all_sounds_off',I,P,I)
write=bind('fluid_synth_write_s16',I,P,I,P,I,I,P,I,I)
with wave.open('/tmp/guitar.wav','wb') as w:
 w.setnchannels(1);w.setsampwidth(2);w.setframerate(44100)
 for n in range(40,89):
  off(s,0);on(s,0,n,85)
  a=np.zeros((132300,2),dtype=np.int16)
  assert write(s,len(a),a.ctypes.data,0,2,a.ctypes.data,1,2)==0
  mono=a.astype(np.float32).mean(axis=1)
  peak=np.max(np.abs(mono));assert peak>0
  mono=mono/peak*24000
  mono[-4410:]*=np.linspace(1,0,4410)
  w.writeframes(mono.astype('<i2').tobytes())
