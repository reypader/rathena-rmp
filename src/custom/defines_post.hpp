// Copyright (c) rAthena Dev Teams - Licensed under GNU GPL
// For more information, see LICENCE in the main folder

#ifndef CONFIG_CUSTOM_DEFINES_POST_HPP
#define CONFIG_CUSTOM_DEFINES_POST_HPP

/**
 * rAthena configuration file (http://rathena.org)
 * For detailed guidance on these check http://rathena.org/wiki/SRC/config/
 **/

/// Disable the renewal level-gap penalty on monster EXP (incl. MVP EXP)
#undef RENEWAL_EXP

/// Disable the renewal level-gap penalty on monster drops (incl. MVP drops)
#undef RENEWAL_DROP

/// A failed refine or grade upgrade never destroys the equipment: it only uses up the materials.
/// Used in clif.cpp (refine and grade windows), script.cpp (failedrefitem) and skill.cpp (Upgrade Weapon).
#define METALING_NO_REFINE_BREAK

/// A failed refine with HD ore does not lower the refine level either. Used in status.cpp (refine database).
#define METALING_NO_HD_DOWNGRADE

#endif /* CONFIG_CUSTOM_DEFINES_POST_HPP */
