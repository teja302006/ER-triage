from scipy import stats
import numpy as np


def t_test(sample1, sample2, equal_var=True):
    t, p = stats.ttest_ind(sample1, sample2, equal_var=equal_var)
    return {'t_stat':float(t),'p_value':float(p)}


def chi_square_test(observed, expected):
    observed = np.array(observed)
    expected = np.array(expected)
    chi2 = ((observed-expected)**2/expected).sum()
    df = len(observed)-1
    p = 1 - stats.chi2.cdf(chi2, df)
    return {'chi2':float(chi2),'p_value':float(p),'df':int(df)}
