"""
Izzo's Algorithm for Lambert's Problem
Python implementation based on MATLAB code from:
https://github.com/jeremyengels/interplanetary-porkchop

Reference: Izzo, D. "Revisiting Lambert's Problem" - ESA Advanced Concepts Team
"""

import numpy as np

def lambert_izzo(r1vec, r2vec, tf, m=0, mu=1.32712440018e11, longway=False):
    """
    Solve Lambert's problem using Izzo's algorithm.
    
    Parameters:
    -----------
    r1vec : np.array
        Initial position vector (km)
    r2vec : np.array
        Final position vector (km)
    tf : float
        Time of flight (days)
    m : int
        Number of complete orbits (0 for single revolution)
    mu : float
        Gravitational parameter (km^3/s^2)
    longway : bool
        True for long way (retrograde), False for short way (prograde)
    
    Returns:
    --------
    V1 : np.array
        Initial velocity vector (km/s)
    V2 : np.array
        Final velocity vector (km/s)
    exitflag : int
        1 for success, -1 for no solution, -2 for failure
    """
    # Constants
    tol = 1e-14
    days = 86400  # seconds per day
    bad = False
    
    # Work with non-dimensional units
    r1 = np.linalg.norm(r1vec)
    r1vec_nd = r1vec / r1
    V = np.sqrt(mu / r1)  # Characteristic velocity
    r2vec_nd = r2vec / r1
    tf_nd = tf * days / (r1 / V)  # Non-dimensional time
    
    # Relevant geometry parameters (non-dimensional)
    mr2vec = np.linalg.norm(r2vec_nd)
    dth = np.arccos(np.clip(np.dot(r1vec_nd, r2vec_nd) / mr2vec, -1, 1))
    
    # Decide whether to use left or right branch, and long or short way
    leftbranch = -1 if m < 0 else 1
    longway_flag = -1 if longway else 1
    m = abs(m)
    tf_nd = abs(tf_nd)
    
    if longway_flag < 0:
        dth = 2 * np.pi - dth
    
    # Derived quantities
    c = np.sqrt(1 + mr2vec**2 - 2 * mr2vec * np.cos(dth))  # Non-dimensional chord
    s = (1 + mr2vec + c) / 2  # Non-dimensional semi-perimeter
    a_min = s / 2  # Minimum energy ellipse semi-major axis
    Lambda = np.sqrt(mr2vec) * np.cos(dth / 2) / s  # Lambda parameter (from Battin)
    
    # Cross product for normal vector
    crossprd = np.cross(r1vec_nd, r2vec_nd)
    mcr = np.linalg.norm(crossprd)
    if mcr < 1e-10:
        # Degenerate case - positions are collinear
        exitflag = -1
        return np.array([0, 0, 0]), np.array([0, 0, 0]), exitflag
    
    nrmunit = crossprd / mcr  # Unit normal vector
    
    # Initial values
    logt = np.log(tf_nd)
    
    # Single revolution (1 solution)
    if m == 0:
        inn1 = -0.5233  # First initial guess
        inn2 = +0.5233  # Second initial guess
        x1 = np.log(1 + inn1)  # Transformed first initial guess
        x2 = np.log(1 + inn2)  # Transformed second initial guess
    else:
        # Multiple revolutions (0, 1 or 2 solutions)
        if leftbranch < 0:
            inn1 = -0.5234  # Left branch
            inn2 = -0.2234
        else:
            inn1 = +0.7234  # Right branch
            inn2 = +0.5234
        x1 = np.tan(inn1 * np.pi / 2)  # Transformed first initial guess
        x2 = np.tan(inn2 * np.pi / 2)  # Transformed second initial guess
    
    # Initial estimates
    xx = np.array([inn1, inn2])
    aa = a_min / (1 - xx**2)
    bbeta = longway_flag * 2 * np.arcsin(np.sqrt((s - c) / 2 / aa))
    aalfa = 2 * np.arccos(np.clip(xx, -1, 1))
    
    # Evaluate time of flight via Lagrange expression
    y12 = aa * np.sqrt(aa) * ((aalfa - np.sin(aalfa)) - (bbeta - np.sin(bbeta)) + 2 * np.pi * m)
    
    # Initial estimates for y
    if m == 0:
        y1 = np.log(y12[0]) - logt
        y2 = np.log(y12[1]) - logt
    else:
        y1 = y12[0] - tf_nd
        y2 = y12[1] - tf_nd
    
    # Solve for x using Newton-Raphson
    err = np.inf
    iterations = 0
    xnew = 0
    
    while err > tol:
        iterations += 1
        # New x using secant method
        if abs(y2 - y1) > 1e-12:
            xnew = (x1 * y2 - y1 * x2) / (y2 - y1)
        else:
            xnew = x1
        
        # Convert back from transformed variable
        if m == 0:
            x = np.exp(xnew) - 1
        else:
            x = np.arctan(xnew) * 2 / np.pi
        
        a = a_min / (1 - x**2)
        
        if x < 1:  # Ellipse
            beta = longway_flag * 2 * np.arcsin(np.sqrt((s - c) / 2 / a))
            alfa = 2 * np.arccos(np.clip(x, -1, 1))
        else:  # Hyperbola
            alfa = 2 * np.arccosh(x)
            beta = longway_flag * 2 * np.arcsinh(np.sqrt((s - c) / (-2 * a)))
        
        # Evaluate time of flight
        if a > 0:
            tof = a * np.sqrt(a) * ((alfa - np.sin(alfa)) - (beta - np.sin(beta)) + 2 * np.pi * m)
        else:
            tof = -a * np.sqrt(-a) * ((np.sinh(alfa) - alfa) - (np.sinh(beta) - beta))
        
        # New value of y
        if m == 0:
            ynew = np.log(tof) - logt
        else:
            ynew = tof - tf_nd
        
        # Save previous and current values
        x1 = x2
        x2 = xnew
        y1 = y2
        y2 = ynew
        
        # Update error
        err = abs(x1 - xnew)
        
        # Escape clause
        if iterations > 500:
            bad = True
            break
    
    if bad:
        exitflag = -2
        return np.array([0, 0, 0]), np.array([0, 0, 0]), exitflag
    
    # Convert converged value of x
    if m == 0:
        x = np.exp(xnew) - 1
    else:
        x = np.arctan(xnew) * 2 / np.pi
    
    # Solution for semi-major axis
    a = a_min / (1 - x**2)
    
    # Calculate psi
    if x < 1:  # Ellipse
        beta = longway_flag * 2 * np.arcsin(np.sqrt((s - c) / 2 / a))
        alfa = 2 * np.arccos(np.clip(x, -1, 1))
        psi = (alfa - beta) / 2
        eta2 = 2 * a * np.sin(psi)**2 / s
        eta = np.sqrt(eta2)
    else:  # Hyperbola
        beta = longway_flag * 2 * np.arcsinh(np.sqrt((c - s) / 2 / a))
        alfa = 2 * np.arccosh(x)
        psi = (alfa - beta) / 2
        eta2 = -2 * a * np.sinh(psi)**2 / s
        eta = np.sqrt(eta2)
    
    # Unit of normalized normal vector
    ih = longway_flag * nrmunit
    
    # Unit vector for normalized r2vec
    r2n = r2vec_nd / mr2vec
    
    # Cross products
    crsprd1 = np.cross(ih, r1vec_nd)
    crsprd2 = np.cross(ih, r2n)
    
    # Radial and tangential directions for departure velocity
    Vr1 = 1 / eta / np.sqrt(a_min) * (2 * Lambda * a_min - Lambda - x * eta)
    Vt1 = np.sqrt(mr2vec / a_min / eta2 * np.sin(dth / 2)**2)
    
    # Radial and tangential directions for arrival velocity
    Vt2 = Vt1 / mr2vec
    Vr2 = (Vt1 - Vt2) / np.tan(dth / 2) - Vr1
    
    # Terminal velocities (in non-dimensional units, then convert back)
    V1_nd = Vr1 * r1vec_nd + Vt1 * crsprd1
    V2_nd = Vr2 * r2n + Vt2 * crsprd2
    
    # Convert back to dimensional units
    V1 = V1_nd * V
    V2 = V2_nd * V
    
    exitflag = 1  # Success
    
    return V1, V2, exitflag

