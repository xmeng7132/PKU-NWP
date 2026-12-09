FC = mpiifort
OPTS = -O3 -assume byterecl -fp-model precise -ftz -no-fma
CPP = cpp -C -P -traditional -ffreestanding
FFLAGS = $(OPTS) $(shell nf-config --fflags)
SOURCES = cm1.F sound.F init_surface.F hifrq.F stopcm1.F sfclay.F input.F kessler.F radtrns3d.F lfoice.F module_ra_rrtmg_sw.F irrad3d.F solve.F turbdiag.F module_mp_radar.F cm1libs.F goddard.F singleton.F radlib3d.F bc.F azimavg.F adv_routines.F soundns.F poiss.F init_terrain.F module_ra_etc.F testcase_simple_phys.F sorad3d.F comm.F interp_routines.F turb.F sounde.F adv.F misclibs.F radiation_driver.F writeout.F writeout_nc.F pdcomp.F morrison.F slab.F maxmin.F constants.F init3d.F getcape.F param.F restart.F oml.F soundcb.F thompson.F diff2.F statpack.F ysu.F pdef.F sfclayrev.F parcel.F init_physics.F module_ra_rrtmg_lw.F module_mp_nssl_2mom.F anelp.F base.F sfcphys.F
OBJECTS = $(SOURCES:.F=.o)
all: ../run/cm1.exe
../run/cm1.exe: $(OBJECTS)
	$(FC) $(OPTS) $(OBJECTS) $(shell nf-config --flibs) -o $@
%.o: %.F
	$(CPP) -DMPI -DNETCDF -DNCFPLUS $< > $*.f90
	$(FC) $(FFLAGS) -c $*.f90 -o $@
cm1.o: azimavg.o base.o constants.o diff2.o hifrq.o init3d.o init_physics.o init_surface.o input.o misclibs.o param.o parcel.o radiation_driver.o radtrns3d.o restart.o solve.o statpack.o turb.o turbdiag.o writeout.o
sound.o: bc.o comm.o constants.o input.o misclibs.o
init_surface.o: constants.o input.o oml.o
hifrq.o: adv.o bc.o cm1libs.o comm.o constants.o input.o
kessler.o: constants.o input.o
radtrns3d.o: irrad3d.o radlib3d.o sorad3d.o
lfoice.o: input.o
module_ra_rrtmg_sw.o: module_ra_etc.o module_ra_rrtmg_lw.o
irrad3d.o: radlib3d.o
solve.o: adv.o adv_routines.o anelp.o bc.o comm.o constants.o diff2.o goddard.o input.o kessler.o lfoice.o misclibs.o module_mp_nssl_2mom.o morrison.o parcel.o pdcomp.o sound.o soundcb.o sounde.o soundns.o testcase_simple_phys.o thompson.o turb.o
turbdiag.o: cm1libs.o constants.o getcape.o input.o interp_routines.o
module_mp_radar.o: module_ra_etc.o
cm1libs.o: constants.o input.o
goddard.o: cm1libs.o constants.o input.o
bc.o: constants.o input.o
azimavg.o: cm1libs.o comm.o constants.o input.o
adv_routines.o: comm.o constants.o input.o pdef.o
soundns.o: bc.o constants.o input.o misclibs.o
poiss.o: input.o singleton.o
init_terrain.o: adv_routines.o bc.o comm.o constants.o input.o
testcase_simple_phys.o: constants.o input.o
sorad3d.o: radlib3d.o
comm.o: bc.o input.o
interp_routines.o: input.o
turb.o: bc.o cm1libs.o comm.o constants.o input.o oml.o sfclay.o sfclayrev.o sfcphys.o slab.o ysu.o
sounde.o: bc.o comm.o constants.o input.o misclibs.o
adv.o: adv_routines.o constants.o input.o pdef.o
misclibs.o: constants.o goddard.o input.o lfoice.o
radiation_driver.o: bc.o constants.o input.o module_ra_etc.o module_ra_rrtmg_lw.o module_ra_rrtmg_sw.o radtrns3d.o
writeout.o: bc.o comm.o constants.o getcape.o input.o misclibs.o writeout_nc.o
writeout_nc.o: constants.o input.o
pdcomp.o: adv.o constants.o input.o poiss.o
morrison.o: constants.o input.o
maxmin.o: input.o
init3d.o: bc.o cm1libs.o comm.o constants.o input.o misclibs.o module_mp_nssl_2mom.o parcel.o poiss.o
param.o: bc.o comm.o constants.o goddard.o init_terrain.o input.o lfoice.o module_mp_nssl_2mom.o morrison.o thompson.o
restart.o: constants.o input.o writeout_nc.o
soundcb.o: bc.o comm.o constants.o input.o misclibs.o
thompson.o: input.o module_mp_radar.o module_ra_etc.o
diff2.o: constants.o input.o
statpack.o: cm1libs.o constants.o input.o maxmin.o misclibs.o writeout_nc.o
pdef.o: bc.o comm.o input.o
parcel.o: bc.o cm1libs.o comm.o constants.o input.o writeout_nc.o
init_physics.o: constants.o goddard.o input.o irrad3d.o module_ra_rrtmg_lw.o module_ra_rrtmg_sw.o radtrns3d.o sfclay.o sfclayrev.o slab.o
module_ra_rrtmg_lw.o: module_ra_etc.o
anelp.o: bc.o constants.o input.o misclibs.o poiss.o
base.o: bc.o cm1libs.o comm.o constants.o getcape.o goddard.o input.o
sfcphys.o: cm1libs.o constants.o input.o

# Avoid pathological Intel 2021.3 optimization time in generated WENO routines.
adv_routines.o: OPTS = -O1 -assume byterecl -fp-model precise -ftz -no-fma
