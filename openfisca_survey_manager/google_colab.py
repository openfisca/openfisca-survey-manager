"""Deprecated OpenFisca-Survey-Manager 7.0 compatibility module (see ``openfisca_survey_manager._compat``).

``create_raw_data_ini`` was not ported to OpenFisca-Data-Manager; this trivial helper is kept here.
"""

import configparser as _configparser
import logging as _logging
from pathlib import Path as _Path

from openfisca_survey_manager._compat import install

install(__name__)

log = _logging.getLogger(__name__)


def create_raw_data_ini(value_by_option_by_section=None):
    """Create raw_data.ini in the default configuration directory of OpenFisca-Data-Manager.

    Args:
      value_by_option_by_section(dict(dict)): Options value by section (Default value = None)
    """
    from openfisca_data_manager.config import paths

    config_parser = _configparser.ConfigParser()
    if value_by_option_by_section is not None:
        for section, value_by_option in value_by_option_by_section.items():
            config_parser.add_section(section)
            for option, value in value_by_option.items():
                config_parser.set(section, option, value)

    path = _Path(paths.default_config_files_directory) / "raw_data.ini"
    with path.open("w") as raw_data_config_file:
        config_parser.write(raw_data_config_file)
    log.info("Wrote raw_data.ini to %s", path)
