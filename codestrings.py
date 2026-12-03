#
#   For strings used in printing code
#

def kernel_params(hrr, need_coeff_ratios, same_center, pure=False):
    """(C++ type with T for the floating point type, name, comment) of every kernel argument"""
    params = [("T*", "integrals", "overwritten, " + ("pure (real solid harmonic) integrals" if pure else "cartesian integrals")
               + " for this grid batch")]
    if hrr:
        params.append(("T*", "base_integrals", "overwritten, base [LA+LB|0] integrals for HRR"))
    params += [("const T*", "v_scaled_boys", "Obara-Saika S-type seed integrals (primitive index slow)"),
               ("const T*", "v_p", "(a + b) where a/b is the exponent of multishell A/B respectively")]
    params += [("const T*", f"v_PG{c}", f"(P{c} - G{c}); P is the GPT combined center; G is a gridpoint (primitive index slow)")
               for c in "xyz"]
    if not same_center:
        params += [("const T*", f"v_PA{c}", f"(P{c} - A{c}); P is the GPT combined center; A is the center of multishell A")
                   for c in "xyz"]
        params += [("T", f"AB{c}", f"(A{c} - B{c}); A/B is the center of multishell A/B, respectively") for c in "xyz"]
    if need_coeff_ratios:
        params.append(("const T*", "v_ratios", "ratios of contraction coefficients to max L coefficient (primitive index slow)"))
    params += [("int", "nprim", "number of primitive shellpairs in this contracted shellpair"),
               ("int", "gb_size", "number of gridpoints in this grid batch")]
    return params

def get_codestrings(hrr, need_coeff_ratios, same_center, pure=False):
    """
    Argument lists of a kernel: (template definition with comments, float instantiation, double
    instantiation, header declaration with comments).
    """
    params = kernel_params(hrr, need_coeff_ratios, same_center, pure)
    last = len(params) - 1

    def commented(end):
        return "\n".join(f"        {(t + ' ' + n + (end if k == last else ',')):<27}//!< {c}"
                         for k, (t, n, c) in enumerate(params))

    def plain(T):
        return "\n".join(f"        {t.replace('T', T)} {n}" + (")" if k == last else ", ")
                         for k, (t, n, _) in enumerate(params))

    return commented(")"), plain("float"), plain("double"), commented(");")
