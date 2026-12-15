"""
============
AortaKidneys
============

These example shows the use of the `~dcmri.AortaKidneys` model to 
fit signals measured in aorta and both kidneys simultaneously. 
"""

# %%
# Import packages
# ---------------
import dcmri as dc

# %%
# Set up the model
# ----------------
aok = dc.InverseAortaKidneys().set({
    'heartlung':'chain',          # Smoother first pass data
    'organs':'2cxm',              # Long acquisition times reveal extravasation # TODO to upper case 2CX for consistency
    'kidneys':'2CF',              # Intracellular agent
    'baseline':'measured',        # Data are available on precontrast T1
    'sequence':'ZTE-3D-SPGR-SS',
    'estimate_bat':'custom',      # Use the dedicated BAT estimator
})

dc.print_quantities(aok.inputs, digits=3)

#data = dc.load_kruk('061', 'pre')
data = dc.load_kruk('008', 'pre')

result = aok.run(data, verbose=2)

# %%

dc.print_quantities(result['popt'], digits=3)

# %%

iso_lk, iso_rk = round(60 * data['nmGFR_lk']), round(60 * data['nmGFR_rk'])
mrr_lk, mrr_rk = round(60 * result['popt']['GFR_lk']), round(60 * result['popt']['GFR_rk'])

print(f"{'GFR (mL/min)':<14}{'Radio-isotope':>15}{'MRR':>8}")
print("-" * 37)
print(f"{'Left kidney':<14}{iso_lk:>15}{mrr_lk:>8}")
print(f"{'Right kidney':<14}{iso_rk:>15}{mrr_rk:>8}")

# %%
aok.plot(data, result, xlim=None)

# sphinx_gallery_start_ignore
# sphinx_gallery_thumbnail_number = -1
# sphinx_gallery_end_ignore