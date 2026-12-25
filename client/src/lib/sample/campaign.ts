// SPDX-FileCopyrightText: 2026 Peter van Liesdonk
// SPDX-License-Identifier: MIT

// A sample campaign, for designing and checking the screens before they show
// the API's data (#332). The campaign is data, in campaign.json, so that no
// code names a list; it gives way to the API's data.

import type { CampaignView } from '#lib/view/types.ts';
import campaign from './campaign.json';

/** The sample campaign, in the shapes the screens take. */
export const sampleCampaign: CampaignView = campaign;
