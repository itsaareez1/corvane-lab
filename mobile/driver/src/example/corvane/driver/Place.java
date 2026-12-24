package example.corvane.driver;

import android.content.Context;
import android.database.Cursor;
import android.location.Location;
import android.location.LocationManager;

/** Is the phone within 200 m of the address? */
class Place {
    static boolean nearby(Context context, String ref) {
        try (Cursor c = new StopsDb(context).read("ref = '" + ref + "'")) {
            Location here = context.getSystemService(LocationManager.class)
                .getLastKnownLocation(LocationManager.GPS_PROVIDER);
            float[] m = new float[1];
            c.moveToFirst();
            Location.distanceBetween(here.getLatitude(), here.getLongitude(),
                c.getDouble(5), c.getDouble(6), m);
            return m[0] <= 200;
        } catch (Exception e) {
            return false;
        }
    }
}
