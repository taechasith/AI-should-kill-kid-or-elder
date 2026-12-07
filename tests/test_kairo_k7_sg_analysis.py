from kairokrisis.k7_sg_analysis import weighted_rate,paired_binary_difference,holm_adjust,missingness

def test_design_estimators():
    assert weighted_rate([1,0],[1,1])==0.5
    assert paired_binary_difference([0,1],[1,1])['difference']==0.5
    assert paired_binary_difference([None],[1])['estimable'] is False
    assert holm_adjust([0.01,0.04]) == [0.02,0.04]
    assert missingness([{'state':'VALID'},{'state':'INVALID'}])=={'VALID':1,'INVALID':1}
