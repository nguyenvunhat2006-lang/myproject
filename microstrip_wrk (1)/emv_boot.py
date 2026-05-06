# -*- coding: utf-8 -*-

import empro.toolkit.adv as adv

def main():
	path=r"C:/duannhathongminh/ads/microstrip_wrk"
	lib=r"microstrip_lib"
	subst=r"microstrip_lib/tech.subst"
	substlib=r"microstrip_lib"
	substname=r"tech"
	cell=r"cell_1"
	view=r"layout"
	libS3D=r"simulation/microstrip_lib/cell_1/_3%D%Viewer/proj_libS3D.xml"
	varDictionary={}
	exprDictionary={}
	adv.loadDesign(path=path, lib=lib, subst=subst, substlib=substlib, substname=substname, cell=cell, view=view, libS3D=libS3D, var_dict=varDictionary, expr_dict=exprDictionary)
